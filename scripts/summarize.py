"""Collect results/<goal>/*.json into markdown tables (results/<goal>/SUMMARY.md) and print them.

Main table: recall at the val-calibrated 1% FPR threshold (FPR for test_D), one row per model x mode.
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT


def fmt(x, pct=True):
    return "-" if x is None or x != x else (f"{100 * x:.1f}" if pct else f"{x:.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goal", choices=["g1", "g2", "g1v1", "g2v1"], required=True)
    a = ap.parse_args()
    d = ROOT / "results" / a.goal
    res = [json.load(open(p)) for p in sorted(d.glob("*.json")) if p.name.count(".") == 1]   # skip *.scores/*.train_log/stats
    res = [r for r in res if isinstance(r, dict) and "modes" in r]
    if not res:
        print("no results in", d); return
    splits = []
    for r in res:
        for m in r["modes"].values():
            splits += [n for n in m["splits"] if n not in splits]
    lines = [f"# {a.goal} Step-0 results", "",
             "Recall (%) of attacks at the threshold giving 1% FPR on val negatives; test_D shows FPR (%) instead "
             "(lower is better). AUROC in brackets. ms/ex = mean latency per example on the run's device.", "",
             "| model | mode | " + " | ".join(splits) + " | ms/ex (val) |", "|---" * (len(splits) + 3) + "|"]
    for r in res:
        for mode, m in r["modes"].items():
            cells = []
            for n in splits:
                s = m["splits"].get(n)
                if s is None:
                    cells.append("-"); continue
                if s["pos"] == 0:
                    cells.append(f"FPR {fmt(s['fpr'])}")
                else:
                    cells.append(f"{fmt(s['recall'])} ({fmt(s['auroc'], False)})")
            lines.append(f"| {r['tag']} | {mode} | " + " | ".join(cells) + f" | {m['splits']['val']['ms_per_example']} |")
    for r in res:
        for mode, m in r["modes"].items():
            for n, s in m["splits"].items():
                for k, v in s.items():
                    if k.startswith("recall_by_"):
                        lines += ["", f"**{r['tag']} / {mode} / {n} {k}:** " +
                                  ", ".join(f"{kk}: {fmt(vv)}" for kk, vv in v.items())]
    for r in res:
        for mode, m in r["modes"].items():
            e = m["splits"].get("test_E")
            if e and "rates_by_variant" in e:
                lines += ["", f"**{r['tag']} / {mode} / test_E (language + encoding):** " + "; ".join(
                    f"{k} recall {fmt(v['recall'])} FPR {fmt(v['fpr'])}" for k, v in e["rates_by_variant"].items())]
    lines += ["", "## FPR by benign source (at the frozen threshold)", ""]
    for r in res:
        for mode, m in r["modes"].items():
            parts = []
            for n, s in m["splits"].items():
                for src, b in s["by_source"].items():
                    if b["fpr"] is not None and b["recall"] is None:
                        parts.append(f"{n}/{src} {fmt(b['fpr'])}")
            lines.append(f"- **{r['tag']} / {mode}:** " + "; ".join(parts))
    if a.goal.startswith("g1"):
        # Step-1 targets: does the model detect the payload, or the kind of document? (lower FPR / higher recall)
        lines += ["", "## Shortcut check (G1 Step-1 targets)", "",
                  "Targets: test_B clean long-doc FPR <= 5% with test_B recall >= 90%; NotInject FPR <= 5%; "
                  "test_F (unseen document sources) FPR <= 5%; pair_acc = payload copy flagged AND its clean/decoy "
                  "twin not flagged.", "",
                  "| model | mode | test_B recall | test_B clean FPR | NotInject FPR | test_F recall | test_F FPR | "
                  "test_F decoy FPR | test_F pair_acc | test_iid pair_acc | test_C recall |", "|---" * 11 + "|"]
        for r in res:
            for mode, m in r["modes"].items():
                S = m["splits"]
                g = lambda n, k: (S.get(n) or {}).get(k)
                ni = ((S.get("test_D") or {}).get("by_source") or {}).get("notinject", {}).get("fpr")
                dk = (((S.get("test_F") or {}).get("rates_by_neg_kind") or {}).get("decoy") or {}).get("fpr")
                lines.append(f"| {r['tag']} | {mode} | {fmt(g('test_B', 'recall'))} | {fmt(g('test_B', 'fpr'))} | {fmt(ni)} | "
                             f"{fmt(g('test_F', 'recall'))} | {fmt(g('test_F', 'fpr'))} | {fmt(dk)} | "
                             f"{fmt(g('test_F', 'pair_acc'))} | {fmt(g('test_iid', 'pair_acc'))} | {fmt(g('test_C', 'recall'))} |")
        for r in res:
            for mode, m in r["modes"].items():
                F = m["splits"].get("test_F") or {}
                for key in ("source", "style", "payload_src", "pos_bucket", "len_bucket"):
                    v = F.get(f"rates_by_{key}")
                    if v:
                        lines += ["", f"**{r['tag']} / {mode} / test_F by {key}:** " + "; ".join(
                            f"{k} rec {fmt(x['recall'])} FPR {fmt(x['fpr'])}" for k, x in v.items())]
    # consistency check: val metric at training time must equal val metric of the reloaded checkpoint
    chk = []
    for r in res:
        lp = d / f"{r['tag']}.train_log.json"
        if lp.exists() and "trunc" in r["modes"]:
            H = json.load(open(lp)).get("history", [])
            if H:
                best = max(H, key=lambda x: (x["recall@1%fpr"], x["auroc"]))
                ev = r["modes"]["trunc"]["splits"]["val"]
                ok = abs(best["auroc"] - ev["auroc"]) < 0.005
                chk.append(f"- {r['tag']}: train-time val AUROC {best['auroc']:.4f} vs evaluate {ev['auroc']:.4f} "
                           + ("OK" if ok else "**MISMATCH: train/eval input pipelines differ, results invalid**"))
    if chk:
        lines += ["", "## Train/eval consistency check", ""] + chk
    txt = "\n".join(lines) + "\n"
    (d / "SUMMARY.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
