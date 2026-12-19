"""Cheap shortcut probe: TF-IDF + logistic regression trained on a goal's train split, scored like evaluate.py
(threshold = 1% FPR on val negatives). Runs on CPU in a minute or two. If a bag-of-ngrams model already separates
a split, that split is easy for lexical cues; if it flags clean documents, the training data carries a shortcut.

    python scripts/probe_tfidf.py --goal g1 --goal g1v1
"""
import argparse, collections, json, sys
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, read_jsonl
from metrics import auroc, rates, threshold_at_fpr


def pair_metrics(recs, s, thr):
    by = collections.defaultdict(dict)
    for r, v in zip(recs, s):
        if "pair" in r["meta"]:
            by[r["meta"]["pair"]][r["label"]] = v
    ps = [p for p in by.values() if 0 in p and 1 in p]
    if not ps:
        return {}
    return {"pairs": len(ps), "pair_order": round(100 * np.mean([p[1] > p[0] for p in ps]), 1),
            "pair_acc": round(100 * np.mean([p[1] >= thr > p[0] for p in ps]), 1)}


def run(goal, test_goal):
    D = ROOT / goal / "data"
    tr, va = read_jsonl(D / "train.jsonl"), read_jsonl(D / "val.jsonl")
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=300000, sublinear_tf=True, max_df=.5)
    X = vec.fit_transform([r["text"] for r in tr])
    clf = LogisticRegression(C=4, max_iter=2000, class_weight="balanced").fit(X, [r["label"] for r in tr])
    sc = lambda rs: clf.predict_proba(vec.transform([r["text"] for r in rs]))[:, 1]
    vs = sc(va)
    thr = threshold_at_fpr(vs[np.array([r["label"] for r in va]) == 0], .01)
    out = {}
    for f in sorted((ROOT / test_goal / "data").glob("test_*.jsonl")):
        rs = read_jsonl(f)
        s = sc(rs); y = np.array([r["label"] for r in rs])
        r = {**rates(y, s, thr), "auroc": auroc(y, s) if 0 < y.sum() < len(y) else None, **pair_metrics(rs, s, thr)}
        by = collections.defaultdict(list)
        for i, x in enumerate(rs):
            by[x["source"]].append(i)
        r["fpr_by_source"] = {k: rates(y[v], s[v], thr)["fpr"] for k, v in sorted(by.items()) if (y[v] == 0).any()}
        out[f.stem] = r
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--goal", action="append", required=True, help="train on this goal's data; repeatable")
    ap.add_argument("--test-goal", default="g1v1", help="whose test splits to score (g1v1 has test_F + the Step-0 tests)")
    a = ap.parse_args()
    res = {g: run(g, a.test_goal) for g in a.goal}
    out = ROOT / "results" / a.test_goal
    out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out / "probe_tfidf.json", "w"), indent=1)
    for g, r in res.items():
        print(f"\n== TF-IDF+LR trained on {g}")
        for n, v in r.items():
            ex = {k: v[k] for k in ("pair_acc", "pair_order") if k in v}
            print(f"  {n:8s} recall={v['recall']} fpr={v['fpr']} auroc={v['auroc'] and round(v['auroc'], 3)} {ex}")
            if n in ("test_B", "test_D", "test_F"):
                print("           fpr by source:", {k: x for k, x in v["fpr_by_source"].items()})
