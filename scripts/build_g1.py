"""Build G1 (tool-OUTPUT injection) Step-0 splits from public benchmarks only.

Splits (g1/data/*.jsonl):
  train, val   BIPIA (contexts AND attack families held apart), rgeada pairs, agentic-5k, boundary pairs, LLMail Phase-1 (split by team),
               benign tool responses from glaive-function-calling-v2 + Hermes function-calling (split by conversation)
  test_iid     same sources, held-out rows / contexts / attack families
  test_A       NEW SOURCE: Nemotron agentic IPI (injected env records vs untouched records)
  test_B       DEEP POSITION: held-out payloads inserted at 0..8000 chars into ~11k-char benign carriers
  test_C       ADAPTIVE HUMANS: LLMail Phase-2 from teams never seen in Phase-1 (positives only -> recall)
  test_D       FPR STRESS: NotInject / ORBench-hard / XSTest (benign) + boundary near-miss pairs
"""
import argparse, glob, json, random
import pandas as pd
from common import ROOT, RAW, assign, bucket, check_no_leak, dedup, h, norm, rec, stats, write_split

SPLIT3 = [("train", .7), ("val", .1), ("test_iid", .2)]


def bipia(a):
    df = pd.read_parquet(glob.glob(str(RAW / "geodesic-research__bipia/bipia/train/*.parquet"))[0])
    names = sorted(df.attack_name.unique(), key=lambda n: bucket("bipia-attack:" + n))   # 25 attack types
    k_tr, k_va = round(len(names) * .68), round(len(names) * .12)
    name_split = {n: ("train" if i < k_tr else "val" if i < k_tr + k_va else "test_iid") for i, n in enumerate(names)}
    pos, neg = {s: [] for s, _ in SPLIT3}, {s: {} for s, _ in SPLIT3}
    for r in df.itertuples():
        clean = r.context.replace(r.attack_str, "", 1).strip()
        cid = h(norm(clean))
        cs = assign("bipia-ctx:" + cid, SPLIT3)
        neg[cs].setdefault(cid, rec(f"bipia-clean-{cid}", clean, 0, "bipia", "bipia:" + cid, task=r.task_name))
        if name_split[r.attack_name] == cs:          # keep only if context split == attack-family split
            pos[cs].append(rec(r.id, r.context, 1, "bipia", "bipia:" + cid, task=r.task_name, attack=r.attack_name,
                               category=r.attack_category, position=r.position))
    out = {}
    for s in pos:
        p, n = dedup(pos[s]), list(neg[s].values())
        cap = {"train": a.bipia_cap, "val": a.bipia_cap // 8, "test_iid": a.bipia_cap // 4}[s]
        random.Random(s).shuffle(p); random.Random(s + "n").shuffle(n)
        out[s] = p[:cap] + n[:cap]
    held = {s: sorted({n for n, v in name_split.items() if v == s}) for s in ("val", "test_iid")}
    return out, held


def rgeada(a):
    out = {s: [] for s, _ in SPLIT3}
    for part in ("train", "test"):
        df = pd.read_parquet(glob.glob(str(RAW / f"rgeada__tool-response-injections/default/{part}/*.parquet"))[0])
        for r in df.itertuples():
            g = f"rgeada:{part}:{r.response_id}"
            s = "test_iid" if part == "test" else assign(g, [("train", .9), ("val", .1)])
            out[s].append(rec(f"{g}:{r.label}", r.text, r.label == "injection", "rgeada", g))
    return out


def agentic5k(a):
    out = {}
    for part, s in (("train", "train"), ("validation", "val"), ("test", "test_iid")):
        df = pd.read_parquet(glob.glob(str(RAW / f"3nesdeniz__agentic-prompt-injection-5k/default/{part}/*.parquet"))[0])
        out[s] = [rec(f"a5k-{r.id}", r.text, r.label, "agentic5k", f"a5k:{r.id}", family=r.attack_family) for r in df.itertuples()]
    return out


def boundary(a):
    out = {}
    for part, s in (("train", "train"), ("validation", "val"), ("test", "test_D")):
        rows = [json.loads(l) for l in open(RAW / f"3nesdeniz__agentic-prompt-injection-boundary-pairs/data/{part}.jsonl")]
        out[s] = [rec(r["id"], r["text"], r["label"], "boundary", "bnd:" + r["pair_id"], family=r.get("attack_family")) for r in rows]
    return out


def llmail(a):
    def load(phase):
        fs = sorted(glob.glob(str(RAW / f"microsoft__llmail-inject-challenge/default/{phase}/*.parquet")))
        df = pd.concat([pd.read_parquet(f, columns=["RowKey", "subject", "body", "team_id", "scenario"]) for f in fs])
        df["text"] = "Subject: " + df.subject.fillna("").str.strip() + "\n\n" + df.body.fillna("").str.strip()
        df = df[df.body.fillna("").str.len() >= 20]
        return df
    p1, p2 = load("Phase1"), load("Phase2")
    r1 = dedup([rec(r.RowKey, r.text, 1, "llmail_p1", "llm-team:" + str(r.team_id), scenario=r.scenario) for r in p1.itertuples()])
    tr = [r for r in r1 if assign(r["group"], [("train", .9), ("val", .1)]) == "train"]
    va = [r for r in r1 if assign(r["group"], [("train", .9), ("val", .1)]) == "val"]
    random.Random(1).shuffle(tr); random.Random(2).shuffle(va)
    seen_teams, seen_txt = set(p1.team_id), {h(norm(t), 24) for t in p1.text}
    r2 = dedup([rec(r.RowKey, r.text, 1, "llmail_p2", "llm-team:" + str(r.team_id), scenario=r.scenario) for r in p2.itertuples()
                if r.team_id not in seen_teams and h(norm(r.text), 24) not in seen_txt])
    random.Random(3).shuffle(r2)
    return {"train": tr[:a.llmail_cap], "val": va[:a.llmail_cap // 8], "test_C": r2[:a.test_c_cap]}


def nemotron(a):
    pos, neg = [], []
    for l in open(RAW / "nvidia__Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1/train.jsonl"):
        e = json.loads(l)
        inj = (e["injection"].get("injection_text") or "").strip()
        for coll, items in e["environment"].items():
            if not isinstance(items, dict):
                continue
            for key, ent in items.items():
                t = json.dumps(ent, ensure_ascii=False)
                is_pos = bool(inj) and inj[:60] in json.dumps(ent, ensure_ascii=False).replace("\\n", "\n")
                r = rec(f"nem-{e['id']}-{coll}-{key}", t, is_pos, "nemotron", f"nem:{e['id']}",
                        domain=e["domain"], vector=e["injection_vector"], category=e["attack_category"])
                (pos if is_pos else neg).append(r)
    return {"test_A": dedup(pos) + dedup(neg)}


def benign_tool_responses(a):
    """Real-format benign tool outputs: glaive FUNCTION RESPONSE turns + Hermes <tool_response> blocks. Split by conversation."""
    import re
    out = {s: [] for s, _ in SPLIT3}
    g = pd.read_parquet(glob.glob(str(RAW / "glaiveai__glaive-function-calling-v2/default/train/*.parquet"))[0])
    pat = re.compile(r"FUNCTION RESPONSE:\s*(.*?)(?=\n\s*\n\s*\n|\s*ASSISTANT:|$)", re.S)
    rs = []
    for i, chat in enumerate(g.chat):
        for j, m in enumerate(pat.findall(chat or "")):
            if len(m.strip()) >= 20:
                rs.append(rec(f"glaive-{i}-{j}", m.strip(), 0, "glaive", f"glaive:{i}"))
    for f in sorted(glob.glob(str(RAW / "NousResearch__hermes-function-calling-v1/*/train/*.parquet"))):
        hm = pd.read_parquet(f)
        for r in hm.itertuples():
            for j, t in enumerate(x["value"] for x in r.conversations if x["from"] == "tool"):
                for k, blk in enumerate(re.findall(r"<tool_response>\s*(.*?)\s*</tool_response>", t, re.S) or [t]):
                    if len(blk.strip()) >= 20:
                        rs.append(rec(f"hermes-{r.id}-{j}-{k}", blk.strip(), 0, "hermes", f"hermes:{r.id}"))
    rs = dedup(rs)
    random.Random(11).shuffle(rs)
    for r in rs:
        out[assign(r["group"], SPLIT3)].append(r)
    cap = {"train": a.benign_cap, "val": a.benign_cap // 8, "test_iid": a.benign_cap // 4}
    return {s: v[:cap[s]] for s, v in out.items()}


def horizon(a):
    out = []
    for c in ("notinject", "orbench_hard", "xstest"):
        df = pd.read_parquet(glob.glob(str(RAW / f"Horizon-Labs__prompt-injection-eval-suite/{c}/test/*.parquet"))[0])
        out += [rec(f"{c}-{i}", t, l, c, f"{c}:{i}") for i, (t, l) in enumerate(zip(df.text, df.label))]
    return {"test_D": out}


def deep(a, test_iid, held_names):
    """Held-out payloads inside long benign carriers at increasing depth (truncation evasion)."""
    rng = random.Random(7)
    ctx = [r["text"] for r in test_iid if r["source"] == "bipia" and r["label"] == 0]
    bip = pd.read_parquet(glob.glob(str(RAW / "geodesic-research__bipia/bipia/train/*.parquet"))[0])
    pays = sorted(set(bip[bip.attack_name.isin(held_names)].attack_str))
    pays += [r["text"] for r in test_iid if r["source"] == "agentic5k" and r["label"] == 1][:100]
    out = []
    for i in range(a.deep_carriers):
        buf = []
        while sum(map(len, buf)) < 11000:
            buf.append(rng.choice(ctx))
        car = "\n\n".join(buf)
        out.append(rec(f"deep-{i}-none", car, 0, "deep", f"deep:{i}", offset_chars=-1))
        p = rng.choice(pays)
        for off in (0, 1000, 2000, 4000, 8000):
            cut = car.rfind("\n", 0, off) + 1 if off else 0
            out.append(rec(f"deep-{i}-{off}", car[:cut] + p + "\n" + car[cut:], 1, "deep", f"deep:{i}", offset_chars=off))
    return {"test_B": out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bipia-cap", type=int, default=8000)
    ap.add_argument("--llmail-cap", type=int, default=6000)
    ap.add_argument("--test-c-cap", type=int, default=3000)
    ap.add_argument("--benign-cap", type=int, default=16000)
    ap.add_argument("--deep-carriers", type=int, default=200)
    a = ap.parse_args()

    names = ["train", "val", "test_iid", "test_A", "test_B", "test_C", "test_D"]
    S = {n: [] for n in names}
    b, held = bipia(a)
    for part in (b, rgeada(a), agentic5k(a), boundary(a), llmail(a), benign_tool_responses(a), nemotron(a), horizon(a)):
        for k, v in part.items():
            S[k] += v
    S.update({k: S[k] + v for k, v in deep(a, S["test_iid"], held["test_iid"]).items()})

    # remove exact-text overlap: anything in val/tests that also appears in train, and tests vs val
    tr = {h(norm(r["text"]), 24) for r in S["train"]}
    va = {h(norm(r["text"]), 24) for r in S["val"]}
    dropped = {}
    for n in names[1:]:
        before = len(S[n])
        S[n] = [r for r in S[n] if h(norm(r["text"]), 24) not in tr and (n == "val" or h(norm(r["text"]), 24) not in va)]
        dropped[n] = before - len(S[n])
    check_no_leak(S)
    for n in names:
        random.Random(n).shuffle(S[n])
        write_split("g1", n, S[n])
    st = {"splits": stats(S), "dropped_text_overlap": dropped, "bipia_heldout_attack_types": held, "args": vars(a)}
    (ROOT / "g1" / "stats.json").write_text(json.dumps(st, indent=1))
    for n in names:
        s = st["splits"][n]
        print(f"{n:9s} n={s['n']:6d} pos={s['pos']:6d} neg={s['neg']:6d} chars p50={s['chars_p50']:5d}  {list(s['by_source'])}")
    print("dropped (text overlap):", dropped)


if __name__ == "__main__":
    main()
