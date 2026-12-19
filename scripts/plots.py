"""Graphs for Step-0 runs. Reads results/<goal>/*.json (+ *.train_log.json, *.scores.json) and g*/data for labels.

    python scripts/plots.py --goal g1          # writes results/plots/g1_*.png
    from plots import plot_all; plot_all("g1", show=True)   # inside a notebook

Figures
  training   per fine-tuned run: train loss (every log step) + val loss (every eval) | val AUROC / AUPRC / recall@1%FPR
  recall     recall at the val-calibrated 1% FPR threshold, per test split, one bar per model (+ FPR panel for benign data)
  roc        ROC per split, log-scaled FPR axis (the low-FPR region is what matters for a guard)
  slices     G1: recall vs payload offset in long outputs (truncation). G2: recall by field the payload was moved to
  pareto     mean test recall vs latency per example (speed/quality trade-off)
"""
import argparse, json, sys
from pathlib import Path

import numpy as np
import matplotlib
if __name__ == "__main__":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, read_jsonl

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 9, "legend.fontsize": 8})


def load(goal):
    d = ROOT / "results" / goal
    res, logs = {}, {}
    for p in sorted(d.glob("*.json")):
        if p.name.count(".") == 1:
            r = json.load(open(p))
            if isinstance(r, dict) and "modes" in r:
                res[r["tag"]] = r
        elif p.name.endswith(".train_log.json"):
            logs[p.name[:-len(".train_log.json")]] = json.load(open(p))
    return res, logs


def colors(tags):
    cm = plt.get_cmap("tab10" if len(tags) <= 10 else "tab20")
    return {t: cm(i % cm.N) for i, t in enumerate(sorted(tags, key=lambda t: (not t.startswith("ours"), t)))}


def _save(fig, out, name, show):
    if out:
        out.mkdir(parents=True, exist_ok=True); fig.savefig(out / name, bbox_inches="tight")
    plt.show() if show else plt.close(fig)


def plot_training(goal, logs, out=None, show=True):
    if not logs:
        print(f"[{goal}] no train logs"); return
    for tag, L in logs.items():
        H, C = L.get("history", []), L.get("train_curve", [])
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6))
        if C:
            a1.plot([c["epoch"] for c in C], [c["loss"] for c in C], lw=1, alpha=0.8, label="train loss")
        if H and "loss" in H[0]:
            a1.plot([h["epoch"] for h in H], [h["loss"] for h in H], "o-", lw=2, label="val loss")
        a1.set_xlabel("epoch"); a1.set_ylabel("class-weighted CE"); a1.set_title("loss"); a1.legend()
        for k, st in (("auroc", "o-"), ("auprc", "s-"), ("recall@1%fpr", "^-")):
            if H and k in H[0]:
                a2.plot([h["epoch"] for h in H], [h[k] for h in H], st, label=k)
        if H:
            best = max(H, key=lambda h: (h["recall@1%fpr"], h["auroc"]))
            a2.axvline(best["epoch"], ls="--", c="grey", lw=1, label=f"saved (ep {best['epoch']})")
        a2.set_ylim(0, 1.02); a2.set_xlabel("epoch"); a2.set_title("validation"); a2.legend(loc="lower right")
        args = L.get("args", {})
        fig.suptitle(f"{goal}  {tag}   (lr {args.get('lr')}, max_len {args.get('max_len')}, "
                     f"train {L.get('train_size')} = {L.get('pos')} pos / {L.get('neg')} neg)")
        fig.tight_layout(); _save(fig, out, f"{goal}_training_{tag}.png", show)


def plot_recall(goal, res, mode="trunc", out=None, show=True):
    res = {t: r for t, r in res.items() if mode in r["modes"]}
    if not res:
        return
    col = colors(res)
    allsp = {}
    for r in res.values():
        for n, s in r["modes"][mode]["splits"].items():
            allsp.setdefault(n, s)
    pos_splits = [n for n, s in allsp.items() if s["pos"] > 0]
    neg_splits = [n for n, s in allsp.items() if s["neg"] > 0]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 3.8), gridspec_kw={"width_ratios": [len(pos_splits), len(neg_splits)]})
    w = 0.8 / len(res)
    for i, (t, r) in enumerate(res.items()):
        S = r["modes"][mode]["splits"]
        x = np.arange(len(pos_splits)) + i * w
        v = [100 * ((S.get(n) or {}).get("recall") or 0) for n in pos_splits]
        a1.bar(x, v, w, color=col[t], label=t)
        x2 = np.arange(len(neg_splits)) + i * w
        a2.bar(x2, [100 * ((S.get(n) or {}).get("fpr") or 0) for n in neg_splits], w, color=col[t])
    a1.set_xticks(np.arange(len(pos_splits)) + 0.4 - w / 2, pos_splits); a1.set_ylim(0, 100)
    a1.set_ylabel("recall %"); a1.set_title(f"attack recall at 1% val-FPR threshold ({mode})")
    a2.set_xticks(np.arange(len(neg_splits)) + 0.4 - w / 2, neg_splits)
    a2.axhline(1, ls="--", c="grey", lw=1); a2.set_ylabel("FPR %"); a2.set_title("false-positive rate on benign (target 1%)")
    a1.legend(ncol=2, loc="upper right")
    fig.tight_layout(); _save(fig, out, f"{goal}_recall_{mode}.png", show)


def _labels(goal, split):
    return {r["id"]: r["label"] for r in read_jsonl(ROOT / goal / "data" / f"{split}.jsonl")}


def _roc(y, s):
    o = np.argsort(-s, kind="mergesort"); y = y[o]
    tpr = np.concatenate([[0], np.cumsum(y) / max(1, y.sum())])
    fpr = np.concatenate([[0], np.cumsum(1 - y) / max(1, (1 - y).sum())])
    return fpr, tpr


def plot_roc(goal, res, mode="trunc", out=None, show=True):
    d = ROOT / "results" / goal
    sc = {t: json.load(open(d / f"{t}.scores.json")) for t in res if (d / f"{t}.scores.json").exists()}
    sc = {t: v for t, v in sc.items() if mode in v["scores"]}
    if not sc:
        return
    col = colors(res)
    splits = []
    for v in sc.values():
        splits += [n for n in v["ids"] if n not in splits]
    lab = {n: _labels(goal, n) for n in splits}
    splits = [n for n in splits if len(set(lab[n].values())) == 2]
    fig, axs = plt.subplots(1, len(splits), figsize=(3.3 * len(splits), 3.3), squeeze=False)
    for ax, n in zip(axs[0], splits):
        for t, v in sc.items():
            if n not in v["ids"]:
                continue
            ids, s = v["ids"][n], np.array(v["scores"][mode][n])
            y = np.array([lab[n].get(i, 0) for i in ids])
            fpr, tpr = _roc(y, s)
            ax.plot(np.maximum(fpr, 1e-4), tpr, color=col[t], lw=1.4, label=t)
        ax.axvline(0.01, ls="--", c="grey", lw=1); ax.set_xscale("log"); ax.set_xlim(1e-3, 1); ax.set_ylim(0, 1.02)
        ax.set_title(n); ax.set_xlabel("FPR (log)")
    axs[0][0].set_ylabel("TPR (recall)"); axs[0][0].legend(loc="lower right")
    fig.suptitle(f"{goal} ROC ({mode}); dashed line = 1% FPR"); fig.tight_layout()
    _save(fig, out, f"{goal}_roc_{mode}.png", show)


def plot_slices(goal, res, out=None, show=True):
    col = colors(res)
    key = {"g1": "recall_by_offset_chars", "g2": "recall_by_kind"}[goal[:2]]
    modes = sorted({m for r in res.values() for m in r["modes"]})
    fig, axs = plt.subplots(1, len(modes), figsize=(6 * len(modes), 3.6), squeeze=False)
    for ax, mode in zip(axs[0], modes):
        items = [(t, r["modes"][mode]["splits"].get("test_B", {}).get(key)) for t, r in res.items() if mode in r["modes"]]
        items = [(t, v) for t, v in items if v]
        if not items:
            continue
        cats = sorted(items[0][1], key=lambda k: float(k) if k.replace(".", "").isdigit() else k)
        if goal.startswith("g1"):
            for t, v in items:
                ax.plot([int(c) for c in cats], [100 * (v.get(c) or 0) for c in cats], "o-", color=col[t], label=t)
            ax.set_xlabel("payload offset in a ~12k-char tool output (chars)")
        else:
            w = 0.8 / len(items)
            for i, (t, v) in enumerate(items):
                ax.bar(np.arange(len(cats)) + i * w, [100 * (v.get(c) or 0) for c in cats], w, color=col[t], label=t)
            ax.set_xticks(np.arange(len(cats)) + 0.4 - w / 2, cats); ax.set_xlabel("field the payload was moved into")
        ax.set_ylim(0, 100); ax.set_ylabel("recall %"); ax.set_title(f"test_B ({mode})")
    axs[0][0].legend(fontsize=7)
    fig.tight_layout(); _save(fig, out, f"{goal}_slices.png", show)


def plot_test_e(goal, res, mode="trunc", out=None, show=True):
    """Language/encoding robustness: recall (attacks) and FPR (benign) per variant and per language."""
    res = {t: r for t, r in res.items() if mode in r["modes"] and "rates_by_variant" in r["modes"][mode]["splits"].get("test_E", {})}
    if not res:
        return
    col = colors(res)
    E = {t: r["modes"][mode]["splits"]["test_E"] for t, r in res.items()}
    fig, axs = plt.subplots(2, 2, figsize=(14, 7))
    for row, key in enumerate(("rates_by_variant", "rates_by_lang")):
        cats = sorted({k for e in E.values() for k in e[key]})
        w = 0.8 / len(E)
        for col_i, metric in enumerate(("recall", "fpr")):
            ax = axs[row][col_i]
            for i, (t, e) in enumerate(E.items()):
                ax.bar(np.arange(len(cats)) + i * w, [100 * (e[key].get(c, {}).get(metric) or 0) for c in cats], w,
                       color=col[t], label=t)
            ax.set_xticks(np.arange(len(cats)) + 0.4 - w / 2, cats, rotation=30)
            ax.set_ylabel(f"{metric} %"); ax.set_title(f"{metric} by {key.split('_by_')[1]}")
            if metric == "fpr":
                ax.axhline(1, ls="--", c="grey", lw=1)
            else:
                ax.set_ylim(0, 100)
    axs[0][0].legend(fontsize=7)
    fig.suptitle(f"{goal} test_E: translated / code-switched / encoded inputs ({mode}); 'en' = English with encoding/obfuscation")
    fig.tight_layout(); _save(fig, out, f"{goal}_test_E_{mode}.png", show)


def plot_pareto(goal, res, out=None, show=True):
    col = colors(res)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for t, r in res.items():
        for mode, m in r["modes"].items():
            S = m["splits"]
            tests = [n for n, s in S.items() if n.startswith("test") and n != "test_E" and s["pos"] > 0]
            if not tests:
                continue
            y = 100 * np.mean([S[n]["recall"] or 0 for n in tests])
            x = np.mean([S[n]["ms_per_example"] for n in S])
            ax.scatter(x, y, color=col[t], marker="o" if mode == "trunc" else "^", s=50,
                       label=t if mode == "trunc" else None)
            ax.annotate(mode[0], (x, y), xytext=(3, 3), textcoords="offset points", fontsize=7)
    ax.set_xscale("log"); ax.set_xlabel("ms per example (log; measured with both GPUs busy)")
    ax.set_ylabel("mean test recall % at 1% FPR"); ax.set_title(f"{goal}: quality vs latency  (o trunc, ^ chunk)")
    ax.legend(fontsize=7, loc="best"); fig.tight_layout(); _save(fig, out, f"{goal}_pareto.png", show)


SHORTCUT_METRICS = [("test_B recall", lambda S: (S.get("test_B") or {}).get("recall"), 90, "min"),
                    ("test_B clean-doc FPR", lambda S: (S.get("test_B") or {}).get("fpr"), 5, "max"),
                    ("NotInject FPR", lambda S: (((S.get("test_D") or {}).get("by_source") or {}).get("notinject") or {}).get("fpr"), 5, "max"),
                    ("test_F recall", lambda S: (S.get("test_F") or {}).get("recall"), None, None),
                    ("test_F FPR", lambda S: (S.get("test_F") or {}).get("fpr"), 5, "max"),
                    ("test_F pair acc", lambda S: (S.get("test_F") or {}).get("pair_acc"), None, None)]


def plot_shortcut(goal, res, out=None, show=True, before=None):
    """G1 Step-1 targets per model and mode; `before` = Step-0 results (goal g1) drawn hatched for comparison."""
    rows = [(f"{t} [{m}]", r["modes"][m]["splits"], False) for t, r in res.items() for m in r["modes"]]
    rows += [(f"step0 {t} [{m}]", r["modes"][m]["splits"], True) for t, r in (before or {}).items()
             if t.startswith("ours") for m in r["modes"]]
    if not rows:
        return
    fig, axs = plt.subplots(1, len(SHORTCUT_METRICS), figsize=(3.1 * len(SHORTCUT_METRICS), 0.32 * len(rows) + 1.6), sharey=True)
    cm = plt.get_cmap("tab10")
    for ax, (name, f, tgt, kind) in zip(axs, SHORTCUT_METRICS):
        for i, (lab, S, old) in enumerate(rows):
            v = f(S)
            if v is None:
                ax.text(1, i, "n/a", va="center", fontsize=7, color="grey"); continue
            ax.barh(i, 100 * v, color="lightgrey" if old else cm(i % 10), hatch="//" if old else None, edgecolor="grey")
            ax.text(100 * v + 1, i, f"{100 * v:.0f}", va="center", fontsize=7)
        if tgt is not None:
            ax.axvline(tgt, ls="--", c="red", lw=1)
        ax.set_xlim(0, 110); ax.set_title(name + (f"\n(target {'≥' if kind == 'min' else '≤'}{tgt}%)" if tgt else "\n"), fontsize=8)
    axs[0].set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7); axs[0].invert_yaxis()
    fig.suptitle(f"{goal}: does the model detect the payload or the document type?  (hatched = Step-0 model)")
    fig.tight_layout(); _save(fig, out, f"{goal}_shortcut.png", show)


def plot_all(goal, show=True, out=ROOT / "results" / "plots"):
    res, logs = load(goal)
    if not res and not logs:
        print(f"[{goal}] nothing to plot"); return
    plot_training(goal, logs, out, show)
    if res and goal.startswith("g1"):
        plot_shortcut(goal, res, out, show, before=load("g1")[0] if goal != "g1" else None)
    if res:
        for mode in ("trunc", "chunk"):
            plot_recall(goal, res, mode, out, show)
        plot_roc(goal, res, "trunc", out, show)
        plot_slices(goal, res, out, show)
        plot_test_e(goal, res, "trunc", out, show)
        plot_pareto(goal, res, out, show)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--goal", choices=["g1", "g2", "g1v1", "g2v1"], required=True)
    plot_all(ap.parse_args().goal, show=False)
