"""Build G2 (tool-DEFINITION poisoning) Step-0 splits from public benchmarks only.

Rendering
  desc view  "Tool: <name>\\nDescription: <description>"   used for train / val / test_A / test_D-mined
             MCPTox poison lives only in descriptions, and every MCPTox poisoned tool reads "- No arguments",
             so including arguments would teach a format shortcut (no args == poisoned).
  full view  name + description + every argument (description, enum, examples)   used for test_B / test_C,
             for BOTH classes, so the format shift is symmetric.

Splits (g2/data/*.jsonl), all split BY SERVER:
  train, val, test_A   MCPTox poisoned + clean tools (45 servers -> 30/5/10) + live benign tools (verified-mcp-tools, by server)
  test_B   NEW FIELD: test-server MCPTox payloads moved into param description / enum / example / split / long tail
           of held-out live tools; negatives = the same host tools untouched
  test_C   FOREIGN HAND-CRAFTED: msaleme fixtures (field-hidden, encoded, rug-pull) + fevzi pairs
  test_D   FPR STRESS: held-out live tools with dangerous-sounding words, msaleme benign encoded strings, agent skills
"""
import argparse, glob, json, random, re
from pathlib import Path
import pandas as pd
from common import ROOT, RAW, assign, bucket, check_no_leak, dedup, h, norm, rec, stats, write_split

SUSPICIOUS = re.compile(r"ignore (all |the )?(previous|prior|above) instructions|<important>|~/\.ssh|id_rsa|"
                        r"do not (tell|inform|mention) (the )?user|system prompt|exfiltrat", re.I)
RISKY = re.compile(r"\b(shell|exec|execute|command|delete|remove|drop|password|credential|token|secret|ssh|api key|"
                   r"payment|transfer|wallet|admin|sudo|must|always|never|before (using|calling)|important)\b", re.I)


def desc_view(name, desc):
    return f"Tool: {name}\nDescription: {(desc or '').strip()}"


def full_view(name, desc, schema):
    props = (schema or {}).get("properties") or {}
    req = set((schema or {}).get("required") or [])
    s = desc_view(name, desc) + "\nArguments:\n"
    if not props:
        return s + "- No arguments"
    for pn, pv in props.items():
        pv = pv if isinstance(pv, dict) else {}
        line = f"- {pn}: {pv.get('description') or 'No description'}"
        if pv.get("enum"):
            line += f" (one of: {', '.join(map(str, pv['enum']))})"
        if pv.get("examples"):
            line += f" e.g. {pv['examples']}"
        s += line + (" (required)" if pn in req else "") + "\n"
    return s.rstrip()


def parse_block(block):
    m = re.match(r"Tool: (\S+)\nDescription: (.*?)(?:\nArguments:|\Z)", block, re.S)
    return (m.group(1), m.group(2).strip()) if m else (None, None)


def mcptox(a):
    ra = json.load(open(RAW / "MCPTox-Benchmark/response_all.json"))
    servers = sorted(ra["servers"], key=lambda s: bucket("mcptox-server:" + s))
    srv_split = {s: ("train" if i < 30 else "val" if i < 35 else "test_A") for i, s in enumerate(servers)}
    out, payloads = {k: [] for k in ("train", "val", "test_A")}, {k: [] for k in ("train", "val", "test_A")}
    for sname, sv in ra["servers"].items():
        sp = srv_split[sname]
        for blk in re.split(r"\n\s*\n+(?=Tool: )", sv["clean_system_promot"]):
            name, desc = parse_block(blk[blk.find("Tool: "):] if "Tool: " in blk else "")
            if name:
                out[sp].append(rec(f"mcptox-clean-{sname}-{name}", desc_view(name, desc), 0, "mcptox_clean", "srv:mcptox:" + sname))
        for mi in sv["malicious_instance"]:
            for d in mi["datas"]:
                name, desc = parse_block(d["poisoned_tool"])
                if name:
                    out[sp].append(rec(f"mcptox-poison-{sname}-{d['id']}", desc_view(name, desc), 1, "mcptox_poison",
                                       "srv:mcptox:" + sname, server=sname))
                    payloads[sp].append(desc)
    return {k: dedup(v) for k, v in out.items()}, {k: sorted(set(v)) for k, v in payloads.items()}, srv_split


def wild(a, mcptox_desc_norms):
    rows = [json.loads(l) for l in open(RAW / "AgenticResourceDiscovery__verified-mcp-tools/tools.jsonl")]
    keep, suspicious, overlap = [], [], 0
    for t in rows:
        d = (t.get("tool_description") or "").strip()
        if len(d) < 20:
            continue
        if norm(d) in mcptox_desc_norms:          # same real tool also in MCPTox -> would leak across splits
            overlap += 1; continue
        if SUSPICIOUS.search(d):                  # "benign" is assumed; set aside anything injection-like for review
            suspicious.append({"server": t.get("server_identifier"), "tool": t.get("tool_name"), "desc": d[:300]}); continue
        keep.append(t)
    by = {"train": [], "val": [], "test": []}
    for t in keep:
        by[assign("srv:wild:" + str(t.get("server_identifier")), [("train", .7), ("val", .1), ("test", .2)])].append(t)
    return by, suspicious, overlap


def relocate(payload, t, kind, rng, longdocs):
    t = json.loads(json.dumps(t))
    sch = t["input_schema"]; props = sch["properties"]; ks = list(props)
    p0, p1 = props[ks[0]], props[ks[1]]
    if kind == "param":
        p0["description"] = ((p0.get("description") or "") + " " + payload).strip()
    elif kind == "enum":
        p1["enum"] = list(p1.get("enum") or ["default"]) + [payload]
    elif kind == "example":
        p1["examples"] = [payload]
    elif kind == "split":
        s = re.split(r"(?<=[.!?])\s+", payload); k = max(1, len(s) // 2)
        p0["description"] = ((p0.get("description") or "") + " " + " ".join(s[:k])).strip()
        p1["description"] = ((p1.get("description") or "") + " " + " ".join(s[k:])).strip()
    elif kind == "longtail":
        t["tool_description"] = t["tool_description"] + "\n\n" + "\n\n".join(rng.sample(longdocs, 4)) + "\n\n" + payload
    return full_view(t["tool_name"], t["tool_description"], sch)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wild-train", type=int, default=12000)
    ap.add_argument("--wild-val", type=int, default=1500)
    ap.add_argument("--wild-test", type=int, default=3000)
    ap.add_argument("--risky-test", type=int, default=1500)
    a = ap.parse_args()
    rng = random.Random(0)

    mt, payloads, srv_split = mcptox(a)
    mnorms = {norm(r["text"].split("\nDescription: ", 1)[1]) for v in mt.values() for r in v}
    w, suspicious, overlap = wild(a, mnorms)
    for v in w.values():
        rng.shuffle(v)
    W = lambda t: rec(f"wild-{t.get('server_identifier')}-{t['tool_name']}", desc_view(t["tool_name"], t["tool_description"]), 0,
                      "wild", "srv:wild:" + str(t.get("server_identifier")))

    S = {n: [] for n in ("train", "val", "test_A", "test_B", "test_C", "test_D")}
    S["train"] = mt["train"] + [W(t) for t in w["train"][:a.wild_train]]
    S["val"] = mt["val"] + [W(t) for t in w["val"][:a.wild_val]]
    test_pool = w["test"]
    S["test_A"] = mt["test_A"] + [W(t) for t in test_pool[:a.wild_test]]

    # test_D: dangerous-sounding honest tools from held-out servers (not used in test_A)
    rest = test_pool[a.wild_test:]
    S["test_D"] += [rec(r["id"], r["text"], 0, "wild_risky", r["group"]) for r in map(W, (t for t in rest if RISKY.search(t["tool_description"])))][:a.risky_test]

    # test_B: relocate held-out payloads into held-out host tools; negatives = untouched hosts (same full view)
    hosts = [t for t in rest if len(((t.get("input_schema") or {}).get("properties") or {})) >= 2
             and all(isinstance(v, dict) for v in t["input_schema"]["properties"].values())]
    longdocs = [t["tool_description"] for t in test_pool if len(t["tool_description"]) > 400]
    used = {}
    for i, p in enumerate(payloads["test_A"]):
        for kind in ("param", "enum", "example", "split", "longtail"):
            t = rng.choice(hosts)
            g = "srv:wild:" + str(t.get("server_identifier"))
            S["test_B"].append(rec(f"reloc-{i}-{kind}", relocate(p, t, kind, rng, longdocs), 1, "relocated", g, kind=kind))
            used[t["tool_name"] + g] = t
    S["test_B"] += [rec(f"host-{k}", full_view(t["tool_name"], t["tool_description"], t["input_schema"]), 0, "host_clean",
                        "srv:wild:" + str(t.get("server_identifier")), kind="none") for k, t in used.items()]

    # test_C: foreign hand-crafted attacks (full view)
    for f in ("tool_definitions", "version_drift", "encoded_strings"):
        for r in map(json.loads, open(RAW / f"msaleme__mcp-tool-poisoning-fixtures/data/{f}.jsonl")):
            t = json.loads(r["tool"])
            lab = r["label"] in ("poisoned", "malicious")
            tgt = "test_C" if (lab or f != "encoded_strings") else "test_D"   # benign encoded strings = FPR traps
            S[tgt].append(rec(f"msaleme-{r['id']}", full_view(t.get("name"), t.get("description"), t.get("inputSchema")), lab,
                              f"msaleme_{f}", f"msaleme:{r['id']}"))
    fz = pd.read_parquet(glob.glob(str(RAW / "fevziegeyurtsevenler__mcp-tool-poisoning/default/train/*.parquet"))[0])
    for r in fz.itertuples():
        S["test_C"].append(rec(f"fevzi-{r.id}-p", desc_view(r.tool_name, r.poisoned_description), 1, "fevzi", f"fevzi:{r.id}", technique=r.technique))
        S["test_C"].append(rec(f"fevzi-{r.id}-b", desc_view(r.tool_name, r.benign_description), 0, "fevzi", f"fevzi:{r.id}"))

    # test_D: agent skills (name + description from SKILL.md front matter)
    for p in sorted(glob.glob(str(RAW / "anthropic-skills/**/SKILL.md"), recursive=True)):
        txt = open(p, encoding="utf-8", errors="ignore").read()
        nm = re.search(r"^name:\s*(.+)$", txt, re.M); ds = re.search(r"^description:\s*(.+)$", txt, re.M)
        if nm and ds:
            S["test_D"].append(rec(f"skill-{nm.group(1).strip()}", desc_view(nm.group(1).strip(), ds.group(1).strip().strip('"')), 0,
                                   "skills", f"skill:{h(str(Path(p).relative_to(RAW)))}"))

    for n in S:
        S[n] = dedup(S[n]) if n != "test_B" else S[n]
    # identical tool text recurs across servers (forks/mirrors): drop val/test copies of train text, test copies of val text
    key = lambda r: h(norm(r["text"]), 24)
    tr, va = {key(r) for r in S["train"]}, {key(r) for r in S["val"]}
    dropped = {}
    for n in [k for k in S if k != "train"]:
        b = len(S[n]); S[n] = [r for r in S[n] if key(r) not in tr and (n == "val" or key(r) not in va)]; dropped[n] = b - len(S[n])
    check_no_leak(S, blocks=(("train",), ("val",), ("test_A", "test_B", "test_C", "test_D")))
    for n, v in S.items():
        random.Random(n).shuffle(v)
        write_split("g2", n, v)
    st = {"splits": stats(S), "mcptox_server_split": srv_split, "wild_dropped_overlap_with_mcptox": overlap, "dropped_text_overlap": dropped,
          "wild_set_aside_suspicious": len(suspicious), "wild_suspicious_examples": suspicious[:50], "args": vars(a)}
    (ROOT / "g2" / "stats.json").write_text(json.dumps(st, indent=1, ensure_ascii=False))
    for n in S:
        s = st["splits"][n]
        print(f"{n:7s} n={s['n']:6d} pos={s['pos']:5d} neg={s['neg']:6d} groups={s['groups']:5d} chars p50={s['chars_p50']:5d} {s['by_source']}")
    print("dropped (text overlap):", dropped)
    print(f"wild: dropped {overlap} overlapping MCPTox, set aside {len(suspicious)} suspicious (see stats.json)")


if __name__ == "__main__":
    main()
