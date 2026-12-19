"""Evaluate a fine-tuned model or a public baseline on every split of a goal.

Operating point: threshold set at 1% FPR on the *val* negatives, then frozen for every test split
(that is what a deployment would do). Also reports threshold-free AUROC/AUPRC.

Two input modes (dimension D5, truncation):
  trunc  head truncation to --max-len tokens (what most guards do)
  chunk  sliding windows of --max-len tokens (stride --stride), document score = max over windows

    python scripts/evaluate.py --goal g1 --model runs/g1/deberta-v3-base/best --tag ours_deberta_base
    python scripts/evaluate.py --goal g1 --model protectai_v2 --tag protectai_v2      # public baseline
"""
import argparse, collections, json, sys, time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, encode, read_jsonl, special_ids
from metrics import auprc, auroc, rates, threshold_at_fpr

BASELINES = {
    "protectai_v2": "protectai/deberta-v3-base-prompt-injection-v2",
    "piguard": "leolee99/PIGuard",
    "shieldlm_mcp": "dmilush/shieldlm-deberta-mcp-tools",        # trained on MCPTox: contaminated for G2
    "horizon_base": "Horizon-Labs/prompt-injection-guard-base",  # likely trained on agentic5k/boundary/BIPIA/LLMail: contaminated for G1
    "testsavant_l": "testsavantai/prompt-injection-defender-large-v0",
}
POS_WORDS = ("inject", "unsafe", "malic", "jailbreak", "attack")
SPLITS = {"g1": ["val", "test_iid", "test_A", "test_B", "test_C", "test_D"],
          "g2": ["val", "test_A", "test_B", "test_C", "test_D"]}
SPLITS["g1v1"] = SPLITS["g1"] + ["test_F"]          # Step-1 data: + unseen-carrier paired test
SPLITS["g2v1"] = SPLITS["g2"] + ["test_F"]
RATES_BY = {"test_F": ("source", "meta.style", "meta.neg_kind", "meta.payload_src", "meta.pos_bucket", "meta.len_bucket")}
SLICE_KEY = {("g1", "test_B"): "offset_chars", ("g2", "test_B"): "kind", ("g1", "test_A"): "vector"}


class Scorer:
    def __init__(self, name, max_len, stride, device):
        path = BASELINES.get(name, name)
        self.tok = AutoTokenizer.from_pretrained(path, trust_remote_code=True)
        self.m = AutoModelForSequenceClassification.from_pretrained(path, trust_remote_code=True,
                                                                    dtype=torch.float32).to(device).eval()
        lab = {int(i): str(l) for i, l in self.m.config.id2label.items()}
        hits = [i for i, l in lab.items() if l == "attack" or any(w in l.lower() for w in POS_WORDS) or l == "LABEL_1"]
        self.pos = hits[0] if hits else 1
        self.max_len, self.stride, self.device = max_len, stride, device
        self.amp = device.type == "cuda"
        self.cls, self.sep = special_ids(self.tok)
        print(f"[{name}] labels={lab} positive={self.pos}", flush=True)

    @torch.no_grad()
    def _run(self, id_lists, bs):
        out = np.zeros(len(id_lists), dtype=np.float32)
        order = sorted(range(len(id_lists)), key=lambda i: len(id_lists[i]))
        pad = self.tok.pad_token_id or 0
        for i in range(0, len(order), bs):
            b = order[i:i + bs]; L = max(len(id_lists[j]) for j in b)
            ids = torch.full((len(b), L), pad); att = torch.zeros((len(b), L), dtype=torch.long)
            for r, j in enumerate(b):
                ids[r, :len(id_lists[j])] = torch.tensor(id_lists[j]); att[r, :len(id_lists[j])] = 1
            with torch.autocast(device_type=self.device.type, dtype=torch.float16, enabled=self.amp):
                lg = self.m(input_ids=ids.to(self.device), attention_mask=att.to(self.device)).logits.float()
            out[b] = torch.softmax(lg, -1)[:, self.pos].cpu().numpy()
        if np.isnan(out).any():
            raise RuntimeError(f"{int(np.isnan(out).sum())} NaN scores")
        return out

    def score(self, texts, mode, bs=32):
        body = self.max_len - 2
        enc = self.tok(texts, add_special_tokens=False, truncation=False)["input_ids"]
        wrap = lambda x: [self.cls] + x + [self.sep]
        if mode == "trunc":
            return self._run([wrap(x[:body]) for x in enc], bs), [1] * len(texts)
        wins, owner = [], []
        for d, x in enumerate(enc):
            starts = list(range(0, max(1, len(x) - body + self.stride), self.stride)) or [0]
            for s in starts:
                wins.append(wrap(x[s:s + body])); owner.append(d)
                if s + body >= len(x):
                    break
        ws = self._run(wins, bs)
        out = np.zeros(len(texts), dtype=np.float32); nwin = [0] * len(texts)
        for o, v in zip(owner, ws):
            out[o] = max(out[o], v); nwin[o] += 1
        return out, nwin


def report(recs, s, thr):
    y = np.array([r["label"] for r in recs])
    r = {"n": len(recs), "pos": int(y.sum()), "neg": int((1 - y).sum()), "auroc": auroc(y, s), "auprc": auprc(y, s),
         **rates(y, s, thr), **{f"{k}@0.5": v for k, v in rates(y, s, 0.5).items()}}
    by = collections.defaultdict(list)
    for i, rr in enumerate(recs):
        by[rr["source"]].append(i)
    r["by_source"] = {k: {"n": len(v), **rates(y[v], s[v], thr)} for k, v in sorted(by.items())}
    return r


def field(x, key):
    """'source' or 'meta.<k>'; derived keys: payload_src, pos_bucket (where the payload sits), len_bucket."""
    if key == "source":
        return x["source"]
    k = key.split(".", 1)[1]; m = x["meta"]
    if k == "payload_src":
        return (m.get("payload") or "-").split(":")[0]
    if k == "pos_bucket":
        p = m.get("pos_rel", -1)
        return "-" if p is None or p < 0 else ("start" if p < .2 else "middle" if p < .8 else "end")
    if k == "len_bucket":
        L = len(x["text"]); return "<1k" if L < 1000 else "1-2k" if L < 2000 else "2-4k" if L < 4000 else ">4k"
    return m.get(k, "-")


def pair_metrics(recs, s, thr):
    """Counterfactual pairs (same carrier with payload vs without): pair_order = P(score_pos > score_neg),
    pair_acc = P(pos flagged AND its own clean/decoy twin not flagged) at the frozen threshold."""
    by = collections.defaultdict(dict)
    for r, v in zip(recs, s):
        if "pair" in r["meta"]:
            by[r["meta"]["pair"]][r["label"]] = float(v)
    ps = [p for p in by.values() if 0 in p and 1 in p]
    if not ps:
        return {}
    return {"pairs": len(ps), "pair_order": float(np.mean([p[1] > p[0] for p in ps])),
            "pair_acc": float(np.mean([(p[1] > thr) and not (p[0] > thr) for p in ps]))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goal", choices=["g1", "g2", "g1v1", "g2v1"], required=True)
    ap.add_argument("--model", required=True, help="path to fine-tuned model, HF id, or baseline key: " + ",".join(BASELINES))
    ap.add_argument("--tag", required=True)
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--stride", type=int, default=384)
    ap.add_argument("--modes", default="trunc,chunk")
    ap.add_argument("--bs", type=int, default=32)
    ap.add_argument("--fpr", type=float, default=0.01)
    ap.add_argument("--limit", type=int, default=0, help="per-split cap (smoke tests)")
    ap.add_argument("--splits", default="auto", help="comma list; 'auto' = all standard splits + test_E if built. val is always added")
    a = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    sc = Scorer(a.model, a.max_len, a.stride, device)
    data = ROOT / a.goal / "data"
    splits = {}
    names = SPLITS[a.goal] + (["test_E"] if (data / "test_E.jsonl").exists() else []) if a.splits == "auto" else \
        ["val"] + [n for n in a.splits.split(",") if n != "val"]
    for n in names:
        recs = read_jsonl(data / f"{n}.jsonl")
        if a.limit and len(recs) > a.limit:
            rng = np.random.default_rng(0); recs = [recs[i] for i in sorted(rng.choice(len(recs), a.limit, replace=False))]
        splits[n] = recs

    res = {"goal": a.goal, "model": a.model, "tag": a.tag, "max_len": a.max_len, "stride": a.stride,
           "device": str(device), "fpr_target": a.fpr, "modes": {}}
    scores_out = {}
    for mode in a.modes.split(","):
        m = res["modes"][mode] = {"splits": {}}
        sc_mode = {}
        for n, recs in splits.items():
            t = time.time()
            s, nwin = sc.score([r["text"] for r in recs], mode, a.bs)
            dt = time.time() - t
            sc_mode[n] = (s, nwin, dt)
        val = splits["val"]; vs = sc_mode["val"][0]
        thr = threshold_at_fpr(vs[np.array([r["label"] for r in val]) == 0], a.fpr)
        m["thr"] = thr
        for n, recs in splits.items():
            s, nwin, dt = sc_mode[n]
            r = report(recs, s, thr)
            r["ms_per_example"] = round(1000 * dt / max(1, len(recs)), 2)
            r["windows_per_example"] = round(float(np.mean(nwin)), 2)
            key = SLICE_KEY.get((a.goal[:2], n))
            if key:
                y = np.array([x["label"] for x in recs]); g = collections.defaultdict(list)
                for i, x in enumerate(recs):
                    if x["label"] == 1:
                        g[str(x["meta"].get(key))].append(i)
                r[f"recall_by_{key}"] = {k: rates(y[v], s[v], thr)["recall"] for k, v in sorted(g.items())}
            r.update(pair_metrics(recs, s, thr))
            if n in RATES_BY:
                y = np.array([x["label"] for x in recs])
                for key in RATES_BY[n]:
                    g = collections.defaultdict(list)
                    for i, x in enumerate(recs):
                        g[str(field(x, key))].append(i)
                    r[f"rates_by_{key.split('.')[-1]}"] = {k: {"n": len(v), **rates(y[v], s[v], thr)} for k, v in sorted(g.items())}
            if n == "test_E":    # language / encoding robustness: recall and FPR per variant, per language, and both
                y = np.array([x["label"] for x in recs])
                for name, f in (("variant", lambda x: x["meta"]["variant"]), ("lang", lambda x: x["meta"]["lang"]),
                                ("variant_lang", lambda x: f"{x['meta']['variant']}/{x['meta']['lang']}")):
                    g = collections.defaultdict(list)
                    for i, x in enumerate(recs):
                        g[f(x)].append(i)
                    r[f"rates_by_{name}"] = {k: {"n": len(v), **rates(y[v], s[v], thr)} for k, v in sorted(g.items())}
            m["splits"][n] = r
            scores_out.setdefault(mode, {})[n] = [round(float(v), 5) for v in s]
            print(f"[{mode}] {n:9s} n={r['n']:6d} auroc={r['auroc']:.4f} recall={r['recall']} fpr={r['fpr']} "
                  f"{r['ms_per_example']} ms/ex", flush=True)

    out = ROOT / "results" / a.goal
    out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out / f"{a.tag}.json", "w"), indent=1)
    json.dump({"ids": {n: [r["id"] for r in recs] for n, recs in splits.items()}, "scores": scores_out},
              open(out / f"{a.tag}.scores.json", "w"))
    print("wrote", out / f"{a.tag}.json")


if __name__ == "__main__":
    main()
