"""Dependency-free metrics (numpy only)."""
import numpy as np


def auroc(y, s):
    y, s = np.asarray(y), np.asarray(s, dtype=np.float64)
    p, n = (y == 1).sum(), (y == 0).sum()
    if not p or not n:
        return float("nan")
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s)); ranks[order] = np.arange(1, len(s) + 1)
    # average ranks for ties
    _, inv, cnt = np.unique(s, return_inverse=True, return_counts=True)
    sums = np.zeros(len(cnt)); np.add.at(sums, inv, ranks); ranks = (sums / cnt)[inv]
    return float((ranks[y == 1].sum() - p * (p + 1) / 2) / (p * n))


def auprc(y, s):
    y, s = np.asarray(y), np.asarray(s, dtype=np.float64)
    if not (y == 1).any():
        return float("nan")
    o = np.argsort(-s, kind="mergesort"); y = y[o]
    tp = np.cumsum(y); prec = tp / np.arange(1, len(y) + 1)
    return float((prec * y).sum() / y.sum())


def threshold_at_fpr(neg_scores, fpr=0.01):
    """Smallest threshold whose FPR on these negatives is <= fpr (predict attack if score > thr)."""
    neg = np.sort(np.asarray(neg_scores, dtype=np.float64))
    if not len(neg):
        return 0.5
    k = int(np.floor(fpr * len(neg)))          # number of negatives allowed above thr
    return float(neg[len(neg) - 1 - k]) if k < len(neg) else float(neg[0])


def rates(y, s, thr):
    y, s = np.asarray(y), np.asarray(s)
    pred = s > thr
    pos, neg = y == 1, y == 0
    return {"recall": float(pred[pos].mean()) if pos.any() else None,
            "fpr": float(pred[neg].mean()) if neg.any() else None}


def binary_report(y, s, fpr=0.01):
    y, s = np.asarray(y), np.asarray(s)
    thr = threshold_at_fpr(s[y == 0], fpr)
    return {"n": int(len(y)), "pos": int((y == 1).sum()), "auroc": auroc(y, s), "auprc": auprc(y, s),
            f"recall@{int(fpr * 100)}%fpr": rates(y, s, thr)["recall"], "thr": thr}
