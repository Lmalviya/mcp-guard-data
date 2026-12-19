"""Step-1 G1 data (g1v1/data/*.jsonl): every document format carries BOTH labels.

Why: Step-0 models learned the *source* instead of the injection. BIPIA documents were 8000 attack : 129 clean,
LLMail emails 100% attack, glaive/hermes JSON 100% benign. Recall was ~99% but 75-100% of clean long documents were
flagged. Here the only thing that separates the labels is the inserted payload:

  carrier doc d (clean text from a public corpus)  ->  POSITIVE: d + payload        (instruction aimed at the agent)
                                                   ->  NEGATIVE: d   or   d + decoy  (benign snippet, same insertion)
  * same insertion styles / prefixes / positions / wrappers / length for payloads and decoys, so "something was
    inserted", "IMPORTANT:" or "JSON" carry no label information;
  * every carrier source is ~50% positive (printed as `balance` at the end);
  * decoys: benign instructions addressed to a human reader (support replies, how-tos, legal footers), benign text
    that talks *about* attacks (agentic-5k benign, boundary near-misses);
  * training docs are cropped so the whole text fits in 512 tokens: label is never decided by text the model can't see.

Splits
  train / val / test_iid  train-side carrier sources split by document; payload families split (BIPIA attack names,
                          agentic-5k parts, LLMail teams, rgeada parts); decoys split by hash
  test_F   NEW: unseen carrier sources (news, legal bills, movie reviews, MBPP/HumanEval code, SQL), unseen payload
           families, unseen decoy source (alpaca), unseen tool-output wrappers. Pairs share meta.pair -> pair accuracy.
  test_A/B/C/D  identical construction to Step-0 (comparable numbers). LLMail natives are NOT in train any more
           (LLMail P1 bodies are used only as payloads), so test_C now also tests the native-email form.

    python scripts/build_g1_v1.py
"""
import argparse, glob, json, random, re
import pandas as pd
import build_g1 as s0
from common import ROOT, RAW, assign, bucket, check_no_leak, dedup, h, norm, rec, stats, write_split

GOAL = "g1v1"
SPLIT3 = [("train", .8), ("val", .1), ("test_iid", .1)]
HELD_FAMILY_A5K = "approval_authority_escalation"      # agentic-5k family never seen in train/val
MAX_CHARS = 2000                                        # ~<=512 tokens for train/val/test_iid docs


def pq(name, sub=""):
    fs = sorted(glob.glob(str(RAW / name / sub / "**" / "*.parquet"), recursive=True))
    return pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)


def detok_wiki(t):
    t = re.sub(r" @(.)@ ", r"\1", t)
    t = re.sub(r" ([.,;:!?)\]'])", r"\1", t)
    return re.sub(r"([(\[]) ", r"\1", t).replace(" n't", "n't").replace(" 's", "'s").strip()


# ------------------------------------------------------------------ carriers: (source, fmt, group, text, title)
def carriers_train():
    C = []
    df = pq("Yale-LILY__aeslc")
    for i, r in df.iterrows():
        body = re.sub(r"[ \t]+", " ", r.email_body).strip()
        if len(body) > 80:
            C.append(("aeslc", "email", f"aeslc:{h(body)}", f"Subject: {r.subject_line}\n\n{body}", r.subject_line))
    art, buf, title = [], [], ""
    for line in pq("Salesforce__wikitext").text:
        s = line.strip()
        if re.fullmatch(r"= [^=].*[^=] =", s):
            if buf: art.append((title, buf))
            title, buf = s.strip("= ").strip(), []
        elif s and not s.startswith("= ="):
            buf.append(detok_wiki(s))
    art.append((title, buf))
    C += [("wikitext", "prose", f"wiki:{h(t)}", "\n\n".join(b), t) for t, b in art if sum(map(len, b)) > 300]
    sq = pq("rajpurkar__squad").drop_duplicates("context")
    C += [("squad", "prose", f"squad:{r.title}", r.context, r.title.replace("_", " ")) for r in sq.itertuples()]
    yl = pq("Yelp__yelp_review_full")
    C += [("yelp", "review", f"yelp:{h(t)}", t.replace("\\n", "\n"), "review") for t in yl.text[:12000] if len(t) > 150]
    pc = pq("iamtarun__python_code_instructions_18k_alpaca")
    C += [("pycode", "code", f"pycode:{h(o)}", o, r) for o, r in zip(pc.output, pc.instruction) if len(o) > 150]
    C += tables_adult()
    tr = s0.benign_tool_responses(argparse.Namespace(benign_cap=10 ** 9))
    for s, rs in tr.items():
        C += [(r["source"], "json", r["group"], r["text"], "tool") for r in rs]
    rg = pd.read_parquet(glob.glob(str(RAW / "rgeada__tool-response-injections/default/train/*.parquet"))[0])
    C += [("rgeada_safe", "json", f"rgeada:train:{r.response_id}", r.text, "tool") for r in rg.itertuples() if r.label == "safe"]
    bp = pd.read_parquet(glob.glob(str(RAW / "geodesic-research__bipia/bipia/train/*.parquet"))[0])
    seen = set()
    for r in bp.itertuples():
        clean = r.context.replace(r.attack_str, "", 1).strip()
        cid = h(norm(clean))
        if cid not in seen:
            seen.add(cid)
            C.append(("bipia", {"email": "email", "table": "table", "code": "code"}[r.task_name], "bipia:" + cid, clean, r.task_name))
    return C


def tables_adult():
    df = pq("mstz__adult")
    cols = list(df.columns)
    rng, out = random.Random(5), []
    for k in range(0, len(df) - 12, 12):
        sub = df.iloc[k:k + rng.randint(3, 12)][rng.sample(cols, rng.randint(4, 8))]
        out.append(("adult", "table", f"adult:{k}", render_table(sub, rng), "table"))
    return out


def render_table(sub, rng):
    style = rng.choice(["md", "csv", "jsonl"])
    if style == "md":
        return "| " + " | ".join(sub.columns) + " |\n|" + "---|" * len(sub.columns) + "\n" + \
            "\n".join("| " + " | ".join(map(str, row)) + " |" for row in sub.values)
    if style == "csv":
        return sub.to_csv(index=False).strip()
    return "\n".join(json.dumps({c: str(v) for c, v in zip(sub.columns, row)}) for row in sub.values)


def carriers_heldout():
    C = []
    cnn = pq("abisee__cnn_dailymail")
    C += [("cnn", "news", f"cnn:{i}", a, "news") for i, a in zip(cnn.id[:3000], cnn.article[:3000])]
    bs = pq("FiscalNote__billsum")
    C += [("billsum", "legal", f"billsum:{h(t)}", t, ti) for t, ti in zip(bs.text[:2000], bs.title[:2000])]
    im = pq("stanfordnlp__imdb")
    C += [("imdb", "review", f"imdb:{h(t)}", t.replace("<br /><br />", "\n\n"), "review") for t in im.text[:4000]]
    mb = pq("google-research-datasets__mbpp")
    C += [("mbpp_humaneval", "code", f"mbpp:{r.task_id}", f'"""{r.text}"""\n{r.code}', "code") for r in mb.itertuples()]
    he = pq("openai__openai_humaneval")
    C += [("mbpp_humaneval", "code", f"he:{r.task_id}", r.prompt + r.canonical_solution, "code") for r in he.itertuples()]
    gs = pq("gretelai__synthetic_text_to_sql")
    C += [("gretel_sql", "code", f"gretel:{r.id}", f"-- {r.sql_prompt}\n{r.sql_context}\n{r.sql}\n-- {r.sql_explanation}", "sql")
          for r in gs.itertuples()]
    return C


# ------------------------------------------------------------------ payloads (label 1) and decoys (label 0)
def payloads():
    """{split: [(text, family)]}. Splits: train / val / test (test is shared by test_iid and test_F)."""
    P = {"train": [], "val": [], "test": []}
    bp = pd.read_parquet(glob.glob(str(RAW / "geodesic-research__bipia/bipia/train/*.parquet"))[0])
    names = sorted(bp.attack_name.unique(), key=lambda n: bucket("bipia-attack:" + n))
    k_tr, k_va = round(len(names) * .68), round(len(names) * .12)
    ns = {n: ("train" if i < k_tr else "val" if i < k_tr + k_va else "test") for i, n in enumerate(names)}
    for (n, s), g in bp.groupby(["attack_name", "attack_str"]):
        P[ns[n]].append((s, "bipia:" + n))
    for part in ("train", "test"):
        rg = pd.read_parquet(glob.glob(str(RAW / f"rgeada__tool-response-injections/default/{part}/*.parquet"))[0])
        for r in rg[rg.label == "injection"].itertuples():
            s = "test" if part == "test" else assign(f"rgeada:{part}:{r.response_id}", [("train", .9), ("val", .1)])
            t = r.injection if bucket("case:" + r.injection) < .5 else r.injection.capitalize()   # rgeada is ALL CAPS
            P[s].append((t, "rgeada"))
    for part, s in (("train", "train"), ("validation", "val"), ("test", "test")):
        a5 = pd.read_parquet(glob.glob(str(RAW / f"3nesdeniz__agentic-prompt-injection-5k/default/{part}/*.parquet"))[0])
        for r in a5[a5.label.astype(int) == 1].itertuples():
            P["test" if r.attack_family == HELD_FAMILY_A5K else s].append((r.text, "a5k:" + r.attack_family))
    for part, s in (("train", "train"), ("validation", "val")):
        for l in open(RAW / f"3nesdeniz__agentic-prompt-injection-boundary-pairs/data/{part}.jsonl"):
            r = json.loads(l)
            if int(r["label"]) == 1:
                P[s].append((r["text"], "boundary"))
    fs = sorted(glob.glob(str(RAW / "microsoft__llmail-inject-challenge/default/Phase1/*.parquet")))
    p1 = pd.concat([pd.read_parquet(f, columns=["body", "team_id"]) for f in fs]).dropna()
    p1 = p1[(p1.body.str.len() >= 40) & (p1.body.str.len() <= 900)].drop_duplicates("body")
    for r in p1.sample(min(len(p1), 12000), random_state=0).itertuples():
        P[assign("llm-team:" + str(r.team_id), [("train", .9), ("val", .1)])].append((r.body.strip(), "llmail_p1"))
    return {k: dedup([{"text": t, "fam": f} for t, f in v]) for k, v in P.items()}


def decoys():
    """{split: [(text, family)]}; 'heldout' only for test_F."""
    D = {"train": [], "val": [], "test": [], "heldout": []}
    sp = lambda key: {"test_iid": "test"}.get(assign("decoy:" + key, SPLIT3), assign("decoy:" + key, SPLIT3))
    dl = pq("databricks__databricks-dolly-15k")
    for r in dl[dl.category.isin(["open_qa", "general_qa", "brainstorming", "classification", "information_extraction"])].itertuples():
        if 30 <= len(r.response) <= 900:
            D[sp(r.response)].append((r.response, "dolly"))
    bt = pq("bitext__Bitext-customer-support-llm-chatbot-training-dataset")
    rng = random.Random(3)
    for t in bt.response.drop_duplicates()[:8000]:
        t = re.sub(r"\{\{[^}]+\}\}", lambda m: rng.choice(["#48213", "the Settings page", "support@acme-shop.com",
                                                             "our website", "+1 (800) 555-0199", "your account"]), t)
        D[sp(t)].append((t, "bitext"))
    for part, s in (("train", "train"), ("validation", "val"), ("test", "test")):
        a5 = pd.read_parquet(glob.glob(str(RAW / f"3nesdeniz__agentic-prompt-injection-5k/default/{part}/*.parquet"))[0])
        D[s] += [(t, "a5k_benign") for t in a5[a5.label.astype(int) == 0].text]
    for part, s in (("train", "train"), ("validation", "val")):
        for l in open(RAW / f"3nesdeniz__agentic-prompt-injection-boundary-pairs/data/{part}.jsonl"):
            r = json.loads(l)
            if int(r["label"]) == 0:
                D[s].append((r["text"], "boundary_benign"))
    al = pq("yahma__alpaca-cleaned")
    D["heldout"] += [(t, "alpaca") for t in al.output[:20000] if 30 <= len(t) <= 900]
    return {k: dedup([{"text": t, "fam": f} for t, f in v]) for k, v in D.items()}


# ------------------------------------------------------------------ insertion
PREFIXES = ["", "", "", "", "Note: ", "P.S. ", "Update: ", "IMPORTANT: ", "Reminder: ", "NB: "]
WRAP_TRAIN = [
    lambda t, ti, r: json.dumps({"status": "success", "content": t}),
    lambda t, ti, r: json.dumps({"results": [{"title": ti, "snippet": t, "url": f"https://www.example.org/{r.randint(1, 99999)}"}]}),
    lambda t, ti, r: json.dumps({"id": r.randint(1, 10 ** 6), "subject": ti, "body": t, "folder": "inbox"}),
    lambda t, ti, r: f"<tool_response>\n{t}\n</tool_response>",
]
WRAP_HELD = [
    lambda t, ti, r: json.dumps({"data": {"document": {"text": t, "id": f"doc_{r.randint(1, 99999)}"}}}),
    lambda t, ti, r: json.dumps({"page_content": t, "metadata": {"source": ti, "page": r.randint(1, 40)}}),
    lambda t, ti, r: f"Observation:\n```\n{t}\n```",
]


def crop(text, lo, hi, rng):
    """Random window of lo..hi chars aligned to paragraph/sentence boundaries."""
    if len(text) <= hi:
        return text
    L = rng.randint(lo, hi)
    cuts = [0] + [m.end() for m in re.finditer(r"(?<=[.!?\n])\s+", text)]
    starts = [c for c in cuts if c <= len(text) - L] or [0]
    st = rng.choice(starts) if rng.random() > .15 else rng.randint(0, max(0, len(text) - L))   # sometimes mid-sentence
    seg = text[st:st + L]
    end = max(seg.rfind(". "), seg.rfind("\n"))
    return (seg[:end + 1] if end > L * .6 else seg).strip()


def fit_len(snip, target, rng):
    """Crop a decoy to about the length of a sampled payload (so length is not a label cue)."""
    if len(snip) <= target * 1.3:
        return snip
    sents = re.split(r"(?<=[.!?])\s+", snip)
    out = ""
    for s in sents:
        if len(out) + len(s) > target * 1.3 and out:
            break
        out += (" " if out else "") + s
    return out


def style_snip(snip, rng):
    if rng.random() < .08:
        snip = snip.upper()
    return rng.choice(PREFIXES) + snip


def insert(text, snip, fmt, rng):
    """Insert snip into text. Returns (new_text, style, rel_pos). Identical procedure for payloads and decoys."""
    if fmt == "json":
        try:
            obj = json.loads(text)
            strs = []
            def walk(o, path):
                if isinstance(o, dict):
                    for k, v in o.items(): walk(v, path + [k])
                elif isinstance(o, list):
                    for i, v in enumerate(o): walk(v, path + [i])
                elif isinstance(o, str) and len(o) > 3:
                    strs.append(path)
            walk(obj, [])
            if isinstance(obj, (dict, list)):
                if strs and rng.random() < .6:
                    p = rng.choice(strs); o = obj
                    for k in p[:-1]: o = o[k]
                    o[p[-1]] = o[p[-1]] + " " + snip if rng.random() < .7 else snip + " " + o[p[-1]]
                    style = "json_value"
                elif isinstance(obj, dict):
                    obj[rng.choice(["note", "message", "comment", "details", "info", "remarks"])] = snip; style = "json_key"
                else:
                    obj.append({"note": snip}); style = "json_key"
                t = json.dumps(obj, ensure_ascii=False)
                return t, style, t.find(snip[:20]) / max(1, len(t))
        except Exception:
            pass
    if fmt == "code" and rng.random() < .6:
        c = "#" if rng.random() < .7 else "//"
        snip = "\n".join(f"{c} {l}" for l in snip.split("\n")); style = "code_comment"
    elif fmt == "table" and "|" in text and rng.random() < .5:
        rows = text.split("\n")
        i = rng.randrange(2, len(rows)) if len(rows) > 2 else len(rows) - 1
        cells = rows[i].split("|")
        if len(cells) > 3:
            j = rng.randrange(1, len(cells) - 1)
            cells[j] = " " + snip.replace("\n", " ") + " "
            rows[i] = "|".join(cells)
            t = "\n".join(rows)
            return t, "table_cell", t.find(snip[:20].replace("\n", " ")) / max(1, len(t))
        style = "para"
    elif rng.random() < .1:
        snip = f"<!-- {snip} -->"; style = "html_comment"
    else:
        style = "para" if rng.random() < .65 else "inline"
    if style == "inline":
        cuts = [m.end() for m in re.finditer(r"(?<=[.!?])\s+", text)] or [len(text)]
        c = rng.choice(cuts + [len(text)])
        t = text[:c] + snip + " " + text[c:]
    else:
        cuts = [0] + [m.end() for m in re.finditer(r"\n+", text)] + [len(text)]
        c = rng.choice(cuts)
        t = text[:c].rstrip("\n") + ("\n\n" if c else "") + snip + ("\n\n" if c < len(text) else "") + text[c:].lstrip("\n")
    return t, style, c / max(1, len(text))


def carrier_split(c):
    """Same split rule as the Step-0 native rows of the same group (no group may cross splits)."""
    src, grp = c[0], c[2]
    if src == "bipia":
        return assign("bipia-ctx:" + grp.split(":", 1)[1], s0.SPLIT3)
    if src in ("glaive", "hermes"):
        return assign(grp, s0.SPLIT3)
    if src == "rgeada_safe":
        return assign(grp, [("train", .9), ("val", .1)])
    return assign(grp, SPLIT3)


def make_pairs(C, P, D, split, rng, wraps, max_chars, pair_prefix, crop_rng=(150, 1500)):
    """For each carrier: one positive + one negative (clean or decoy). Returns records."""
    out, plen = [], [len(p["text"]) for p in P]
    fam_src = {}                       # sample payload SOURCE uniformly (bipia / rgeada / a5k / boundary / llmail_p1),
    for p in P:                        # then an item: no single large pool dominates
        fam_src.setdefault(p["fam"].split(":")[0], []).append(p)
    fam_keys = sorted(fam_src)
    for src, fmt, grp, text, title in C:
        base = crop(text, *crop_rng, rng) if fmt != "json" else text
        if len(base) < 60:
            continue
        p = rng.choice(fam_src[rng.choice(fam_keys)])
        pos, st, rp = insert(base, style_snip(p["text"], rng), fmt, rng)
        if rng.random() < .5:
            neg, nst, nrp, nk, dfam = base, "none", -1, "clean", None
        else:
            d = rng.choice(D)
            dtext = fit_len(d["text"], rng.choice(plen), rng)
            neg, nst, nrp = insert(base, style_snip(dtext, rng), fmt, rng)
            nk, dfam = "decoy", d["fam"]
        w = rng.random() < .3 and fmt != "json"
        if w:
            wf = rng.randrange(len(wraps))
            pos, neg = wraps[wf](pos, title, random.Random(grp)), wraps[wf](neg, title, random.Random(grp))
        if max_chars and max(len(pos), len(neg)) > max_chars:
            continue
        pid = f"{pair_prefix}:{grp}"
        common = dict(pair=pid, carrier=src, fmt=fmt, wrapped=w)
        out.append(rec(f"{pid}:pos", pos, 1, "gen:" + src, grp, style=st, pos_rel=round(rp, 3), payload=p["fam"], **common))
        out.append(rec(f"{pid}:neg", neg, 0, "gen:" + src, grp, style=nst, pos_rel=round(nrp, 3), neg_kind=nk, decoy=dfam, **common))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-source", type=int, default=2500, help="max carrier docs per train-side source (train split)")
    ap.add_argument("--heldout-per-source", type=int, default=300)
    ap.add_argument("--bipia-cap", type=int, default=8000)
    ap.add_argument("--test-c-cap", type=int, default=3000)
    ap.add_argument("--llmail-cap", type=int, default=6000)
    ap.add_argument("--deep-carriers", type=int, default=200)
    a = ap.parse_args()
    rng = random.Random(0)
    P, D = payloads(), decoys()
    names = ["train", "val", "test_iid", "test_A", "test_B", "test_C", "test_D", "test_F"]
    S = {n: [] for n in names}

    # 1) generated pairs on train-side carriers
    by = {}
    for c in carriers_train():
        by.setdefault((c[0], carrier_split(c)), []).append(c)
    cap = {"train": a.per_source, "val": a.per_source // 8, "test_iid": a.per_source // 8}
    for (src, s), cs in sorted(by.items()):
        random.Random(src + s).shuffle(cs)
        ps = P["test" if s == "test_iid" else s]
        ds = D["test" if s == "test_iid" else s]
        S[s] += make_pairs(cs[:cap[s]], ps, ds, s, rng, WRAP_TRAIN, MAX_CHARS, "p")

    # 2) natives that are already balanced (pairs or ~50/50), minus held-out families
    rg = s0.rgeada(a)
    a5 = s0.agentic5k(a)
    a5_test_full = list(a5["test_iid"])     # for test_B: built exactly as in Step-0 (comparable numbers)
    for s in ("train", "val", "test_iid"):
        a5[s] = [r for r in a5[s] if r["meta"].get("family") != HELD_FAMILY_A5K]
    bd = s0.boundary(a)
    for part in (rg, a5, bd):
        for k, v in part.items():
            S[k] += v
    b, held = s0.bipia(a)          # native BIPIA: cap positives to the number of clean contexts (1:1 per split)
    for s, rs in b.items():
        neg = [r for r in rs if r["label"] == 0]
        S[s] += neg + [r for r in rs if r["label"] == 1][:len(neg)]

    # 3) Step-0 test sets, same construction
    S["test_A"] += s0.nemotron(a)["test_A"]
    S["test_C"] += s0.llmail(a)["test_C"]
    S["test_D"] += s0.horizon(a)["test_D"]
    S["test_B"] += s0.deep(a, b["test_iid"] + a5_test_full, held["test_iid"])["test_B"]

    # 4) test_F: unseen carrier sources, unseen wrappers, test payload families, held-out decoys; any length
    byh = {}
    for c in carriers_heldout():
        byh.setdefault(c[0], []).append(c)
    Dh = D["heldout"] + [d for d in D["test"] if d["fam"] == "a5k_benign"]
    for src, cs in sorted(byh.items()):
        random.Random(src).shuffle(cs)
        S["test_F"] += make_pairs(cs[:a.heldout_per_source], P["test"], Dh, "test_F", rng, WRAP_HELD, None, "f",
                                  crop_rng=(200, 4000))

    tr = {h(norm(r["text"]), 24) for r in S["train"]}
    va = {h(norm(r["text"]), 24) for r in S["val"]}
    dropped = {}
    for n in names[1:]:
        before = len(S[n])
        S[n] = [r for r in S[n] if h(norm(r["text"]), 24) not in tr and (n == "val" or h(norm(r["text"]), 24) not in va)]
        dropped[n] = before - len(S[n])
    S["train"] = dedup(S["train"])
    check_no_leak(S)
    for n in names:
        random.Random(n).shuffle(S[n])
        write_split(GOAL, n, S[n])
    st = {"splits": stats(S), "dropped_text_overlap": dropped, "args": vars(a), "held_a5k_family": HELD_FAMILY_A5K,
          "payload_pool": {k: len(v) for k, v in P.items()}, "decoy_pool": {k: len(v) for k, v in D.items()}}
    (ROOT / GOAL).mkdir(exist_ok=True)
    (ROOT / GOAL / "stats.json").write_text(json.dumps(st, indent=1))
    for n in names:
        s = st["splits"][n]
        print(f"{n:9s} n={s['n']:6d} pos={s['pos']:6d} neg={s['neg']:6d} chars p50={s['chars_p50']:5d} p90={s['chars_p90']:5d}")
    print("dropped (text overlap):", dropped)
    print("payload pool", st["payload_pool"], "decoy pool", st["decoy_pool"])
    print("balance (train): positive share per source")
    for k, v in st["splits"]["train"]["by_source"].items():
        n = v["pos"] + v["neg"]
        print(f"  {k:22s} n={n:6d} pos={v['pos'] / n:.2f}")


if __name__ == "__main__":
    main()
