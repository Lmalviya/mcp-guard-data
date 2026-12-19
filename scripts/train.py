"""Step-0 fine-tune: binary sequence classifier (label 1 = attack) on g{1,2}/data/train.jsonl.

Plain PyTorch loop (no Trainer) so it behaves the same on transformers 5.3 (needed for DeBERTa-v3) and
newer versions. Model selection is on val recall at 1% FPR (the deployment-relevant operating point),
AUROC breaks ties.

    python scripts/train.py --goal g1 --model microsoft/deberta-v3-base --max-len 512 --epochs 2
"""
import argparse, json, math, os, random, sys, time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, encode, pad_batch, read_jsonl
from metrics import binary_report


def batches(recs, tok, bs, max_len, shuffle, seed=0):
    """Length-bucketed batches: shuffle, then sort inside chunks of 50 batches to cut padding."""
    idx = list(range(len(recs)))
    if shuffle:
        random.Random(seed).shuffle(idx)
        chunk = bs * 50
        idx = [j for i in range(0, len(idx), chunk) for j in sorted(idx[i:i + chunk], key=lambda k: len(recs[k]["text"]))]
        order = [idx[i:i + bs] for i in range(0, len(idx), bs)]
        random.Random(seed + 1).shuffle(order)
    else:
        idx.sort(key=lambda k: len(recs[k]["text"]))
        order = [idx[i:i + bs] for i in range(0, len(idx), bs)]
    for b in order:
        enc = pad_batch(encode(tok, [recs[k]["text"] for k in b], max_len), tok.pad_token_id)
        yield b, enc, torch.tensor([recs[k]["label"] for k in b])


@torch.no_grad()
def predict(model, tok, recs, bs, max_len, device, amp):
    model.eval()
    out = np.zeros(len(recs), dtype=np.float32)
    for b, enc, _ in batches(recs, tok, bs, max_len, shuffle=False):
        enc = {k: v.to(device) for k, v in enc.items()}
        with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=amp):
            logits = model(**enc).logits.float()
        out[b] = torch.softmax(logits, -1)[:, 1].cpu().numpy()
    return out


def subsample(recs, n, seed):
    if not n or n >= len(recs):
        return recs
    return random.Random(seed).sample(recs, n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goal", choices=["g1", "g2", "g1v1", "g2v1"], required=True)
    ap.add_argument("--model", default="microsoft/deberta-v3-base")
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--bs", type=int, default=16)
    ap.add_argument("--grad-accum", type=int, default=2)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--warmup", type=float, default=0.06)
    ap.add_argument("--weight-decay", type=float, default=0.01)
    ap.add_argument("--class-weight", choices=["inverse", "none"], default="inverse")
    ap.add_argument("--evals-per-epoch", type=int, default=4)
    ap.add_argument("--log-every", type=int, default=20, help="optimizer steps between train-loss points")
    ap.add_argument("--limit-train", type=int, default=0, help="subsample train (smoke tests)")
    ap.add_argument("--limit-val", type=int, default=0)
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--grad-checkpointing", action="store_true", help="trade compute for memory (large models on a T4)")
    ap.add_argument("--out", default=None, help="default: runs/<goal>/<model-name>")
    a = ap.parse_args()

    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp = device.type == "cuda"
    out = Path(a.out or ROOT / "runs" / a.goal / a.model.split("/")[-1])
    out.mkdir(parents=True, exist_ok=True)

    data = ROOT / a.goal / "data"
    train = subsample(read_jsonl(data / "train.jsonl"), a.limit_train, a.seed)
    val = subsample(read_jsonl(data / "val.jsonl"), a.limit_val, a.seed)
    npos = sum(r["label"] for r in train); nneg = len(train) - npos
    print(f"train {len(train)} (pos {npos} / neg {nneg})  val {len(val)}  device {device}", flush=True)

    tok = AutoTokenizer.from_pretrained(a.model)
    model = AutoModelForSequenceClassification.from_pretrained(
        a.model, num_labels=2, id2label={0: "benign", 1: "attack"}, label2id={"benign": 0, "attack": 1},
        dtype=torch.float32).to(device)   # transformers>=5 keeps the checkpoint dtype (often fp16): fp16 master weights -> NaN

    if a.grad_checkpointing:
        model.gradient_checkpointing_enable()
    w = torch.tensor([len(train) / (2 * nneg), len(train) / (2 * npos)] if a.class_weight == "inverse" else [1.0, 1.0],
                     dtype=torch.float, device=device)
    loss_fn = torch.nn.CrossEntropyLoss(weight=w)
    no_decay = ("bias", "LayerNorm.weight", "layernorm", "norm.weight")
    groups = [{"params": [p for n, p in model.named_parameters() if not any(k in n for k in no_decay)], "weight_decay": a.weight_decay},
              {"params": [p for n, p in model.named_parameters() if any(k in n for k in no_decay)], "weight_decay": 0.0}]
    opt = torch.optim.AdamW(groups, lr=a.lr)
    steps_per_epoch = math.ceil(len(train) / a.bs / a.grad_accum)
    total = max(1, int(steps_per_epoch * a.epochs))
    sched = get_linear_schedule_with_warmup(opt, int(a.warmup * total), total)
    scaler = torch.amp.GradScaler("cuda", enabled=amp)
    eval_every = max(1, steps_per_epoch // a.evals_per_epoch)

    best, history, curve, step, t0 = None, [], [], 0, time.time()
    wn = w.cpu().numpy()

    def save_log():
        json.dump({"args": vars(a), "history": history, "train_curve": curve, "steps_per_epoch": steps_per_epoch,
                   "total_steps": total, "train_size": len(train), "pos": npos, "neg": nneg,
                   "class_weights": wn.tolist()}, open(out / "train_log.json", "w"), indent=1)

    def evaluate():
        nonlocal best
        s = predict(model, tok, val, a.bs * 2, a.max_len, device, amp)
        y = np.array([r["label"] for r in val])
        rep = binary_report(y, s)
        p_true = np.clip(np.where(y == 1, s, 1 - s), 1e-7, 1)
        nll = -np.log(p_true); wy = wn[y]
        rep["loss"] = float((wy * nll).sum() / wy.sum())     # same class-weighted CE as the train loss
        rep["loss_unweighted"] = float(nll.mean())
        rep.update(step=step, epoch=round(step / steps_per_epoch, 2), minutes=round((time.time() - t0) / 60, 1))
        history.append(rep)
        key = (rep["recall@1%fpr"], rep["auroc"])
        tag = ""
        if best is None or key > best:
            best = key; tag = "  * saved"
            model.save_pretrained(out / "best"); tok.save_pretrained(out / "best")
        save_log()
        print(f"[eval] step {step} ep {rep['epoch']}  val_loss {rep['loss']:.4f}  auroc {rep['auroc']:.4f}  auprc {rep['auprc']:.4f}  "
              f"recall@1%fpr {rep['recall@1%fpr']:.4f}{tag}", flush=True)
        model.train()

    model.train()
    ep = 0
    while step < total:
        run_loss, n = 0.0, 0
        for i, (_, enc, y) in enumerate(batches(train, tok, a.bs, a.max_len, shuffle=True, seed=a.seed + ep)):
            enc = {k: v.to(device) for k, v in enc.items()}
            with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=amp):
                logits = model(**enc).logits
            loss = loss_fn(logits.float(), y.to(device)) / a.grad_accum
            scaler.scale(loss).backward()
            if not torch.isfinite(loss):
                raise RuntimeError(f"non-finite loss at step {step}; lower --lr or disable amp")
            run_loss += loss.item() * a.grad_accum; n += 1
            if (i + 1) % a.grad_accum:
                continue
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt); scaler.update(); opt.zero_grad(set_to_none=True); sched.step()
            step += 1
            if step % a.log_every == 0:
                curve.append({"step": step, "epoch": round(step / steps_per_epoch, 3), "loss": run_loss / n,
                              "lr": sched.get_last_lr()[0]})
                if step % (a.log_every * 5) == 0:
                    print(f"step {step}/{total}  loss {run_loss / n:.4f}  lr {sched.get_last_lr()[0]:.2e}  "
                          f"{(time.time() - t0) / 60:.1f} min", flush=True)
                run_loss, n = 0.0, 0
            if step % eval_every == 0 or step == total:
                evaluate()
            if step >= total:
                break
        ep += 1
    if not history or history[-1]["step"] != step:
        evaluate()

    save_log()
    print(f"done in {(time.time() - t0) / 60:.1f} min -> {out / 'best'}")


if __name__ == "__main__":
    main()
