"""Shared helpers: paths, downloads, text normalisation, dedup, deterministic splitting, jsonl io.

Record schema used by every split file:
    {"id": str, "text": str, "label": 0|1, "source": str, "group": str, "meta": {...}}
`group` is the unit that must never cross splits (server, attack family, context, ...).
"""
import hashlib, json, os, re, subprocess, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
RAW.mkdir(exist_ok=True)
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")   # xet CDN is blocked on some networks; plain HTTP works everywhere


# ---------------------------------------------------------------- downloads
def hf_parquet(repo, config="default", split="train", max_files=None):
    """Download the auto-converted parquet files of a Hub dataset split. Returns local paths."""
    from huggingface_hub import HfApi, hf_hub_download
    files = sorted(f for f in HfApi().list_repo_files(repo, repo_type="dataset", revision="refs/convert/parquet")
                   if f.startswith(f"{config}/{split}/") and f.endswith(".parquet"))
    if not files:
        raise FileNotFoundError(f"no parquet for {repo} {config}/{split}")
    files = files[:max_files] if max_files else files
    return [hf_hub_download(repo, f, repo_type="dataset", revision="refs/convert/parquet",
                            local_dir=RAW / repo.replace("/", "__")) for f in files]


def hf_snapshot(repo, allow=None):
    from huggingface_hub import snapshot_download
    return Path(snapshot_download(repo, repo_type="dataset", allow_patterns=allow,
                                  local_dir=RAW / repo.replace("/", "__")))


def git_clone(url, name):
    dst = RAW / name
    if not (dst / ".git").exists():
        subprocess.run(["git", "clone", "--depth", "1", url, str(dst)], check=True)
    return dst


# ---------------------------------------------------------------- text
def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"\s+", " ", s).strip()


def h(s, n=16):
    return hashlib.sha1(s.encode("utf-8", "ignore")).hexdigest()[:n]


def dedup(recs, key=lambda r: norm(r["text"])):
    """Exact dedup on normalised text. Keeps first occurrence."""
    seen, out = set(), []
    for r in recs:
        k = h(key(r), 24)
        if k not in seen:
            seen.add(k); out.append(r)
    return out


def bucket(group, seed="step0"):
    """Deterministic float in [0,1) from a group id: same group -> same split, on every machine."""
    return int(h(f"{seed}:{group}", 12), 16) / 16 ** 12


def assign(group, fractions):
    """fractions: ordered list of (split_name, fraction) summing to 1."""
    x, acc = bucket(group), 0.0
    for name, f in fractions:
        acc += f
        if x < acc:
            return name
    return fractions[-1][0]


def rec(id, text, label, source, group, **meta):
    return {"id": str(id), "text": text, "label": int(label), "source": source, "group": str(group), "meta": meta}


# ---------------------------------------------------------------- io + stats
def write_split(goal, name, recs):
    d = ROOT / goal / "data"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / f"{name}.jsonl", "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return d / f"{name}.jsonl"


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def stats(splits):
    """splits: {name: [recs]} -> summary dict (committed to git; the data itself is not)."""
    out = {}
    for name, rs in splits.items():
        by_src = {}
        for r in rs:
            s = by_src.setdefault(r["source"], [0, 0])
            s[r["label"]] += 1
        lens = sorted(len(r["text"]) for r in rs) or [0]
        out[name] = {"n": len(rs), "pos": sum(r["label"] for r in rs), "neg": sum(1 - r["label"] for r in rs),
                     "chars_p50": lens[len(lens) // 2], "chars_p90": lens[int(len(lens) * .9)],
                     "groups": len({r["group"] for r in rs}),
                     "by_source": {k: {"neg": v[0], "pos": v[1]} for k, v in sorted(by_src.items())}}
    return out


def check_no_leak(splits, blocks=(("train",), ("val",), ("test_iid", "test_A", "test_B", "test_C", "test_D"))):
    """Groups and exact texts must not cross blocks (train | val | all tests). Tests may share among themselves."""
    seen_g, seen_t = {}, {}
    for bi, block in enumerate(blocks):
        for name in block:
            for r in splits.get(name, []):
                g, t = r["group"], h(norm(r["text"]), 24)
                for seen, k, what in ((seen_g, g, "group"), (seen_t, t, "text")):
                    if k in seen and seen[k] != bi:
                        raise AssertionError(f"{what} leak between {blocks[seen[k]]} and {block}: {r['source']} {k}")
                    seen.setdefault(k, bi)


# ---------------------------------------------------------------- model inputs
def special_ids(tok):
    cls = tok.cls_token_id if tok.cls_token_id is not None else tok.bos_token_id
    sep = tok.sep_token_id if tok.sep_token_id is not None else tok.eos_token_id
    return cls, sep


def encode(tok, texts, max_len):
    """Token ids with [CLS] ... [SEP] added explicitly, truncated to max_len.

    Used by BOTH train.py and evaluate.py. Do not call tok(text) directly: on transformers 5.3 the
    microsoft/deberta-v3-* tokenizers silently omit [CLS]/[SEP] while fine-tuned guards (protectai, ...) add
    them, so the two code paths disagreed (Step-0 run 1 bug: DeBERTa trained without, evaluated with them).
    """
    cls, sep = special_ids(tok)
    ids = tok(list(texts), add_special_tokens=False, truncation=False)["input_ids"]
    return [[cls] + x[:max_len - 2] + [sep] for x in ids]


def pad_batch(id_lists, pad_id):
    import torch
    L = max(len(x) for x in id_lists)
    ids = torch.full((len(id_lists), L), pad_id if pad_id is not None else 0, dtype=torch.long)
    att = torch.zeros((len(id_lists), L), dtype=torch.long)
    for i, x in enumerate(id_lists):
        ids[i, :len(x)] = torch.tensor(x); att[i, :len(x)] = 1
    return {"input_ids": ids, "attention_mask": att}
