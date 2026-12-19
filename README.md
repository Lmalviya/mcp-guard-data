# mcp-guard-data

Data for training and evaluating two defence models for tool-using agents:

| Goal | Model | Reads | When |
|---|---|---|---|
| **G1** | call-time guard | one tool **output** (API JSON, email, web page, file, table, code) | every tool call; must be fast |
| **G2** | registration-time vetter | one full tool **definition** (name, description, parameter descriptions, enums, examples) | once per tool, cacheable |

Both answer: *does this untrusted text carry an instruction aimed at the agent?* G2 also says which field.

## Layout

```
sources.yaml        every upstream dataset: id, licence, size, role (train / eval / held-out)
scripts/            download + build scripts (rebuild everything from sources.yaml)
g1/                 G1 splits we build (train / val / test_A..D)
g2/                 G2 splits we build (train / val / test_A..D)
raw/                upstream downloads (git-ignored, never committed)
```

## What is committed and what is not

- **Committed:** build scripts, the source manifest, and data **we generate** (relocated / paraphrased payloads, mined hard negatives, split index files), with attribution to the sources they derive from.
- **Not committed:** raw copies of upstream datasets. They are downloaded into `raw/` by the scripts. This keeps the repo small (GitHub has a 100 MB file limit) and avoids re-hosting other people's data.
- **Licences:** most sources are CC-BY 4.0, Apache-2.0 or MIT, which allow derived data with attribution. Two exceptions:
  - anything derived from **BIPIA** must stay **CC-BY-SA 4.0**;
  - the **Horizon-Labs eval suite** (licence "other") is used for evaluation only and never copied here.

## Evaluation rule

Splits are made **by source / server / attack family, never by random row**. Tools from one server, and payloads from one template, are near-duplicates. Several public detectors were also trained on some of these sources (e.g. ShieldLM-MCP on MCPTox), and `sources.yaml` records this so tests stay fair.

## Step-0 pipeline (benchmark data only)

```bash
pip install "transformers==5.3.0" huggingface_hub pyarrow pandas   # DeBERTa-v3 classifiers break on transformers 5.4-5.22
export HF_HUB_DISABLE_XET=1
python scripts/download.py --goal all           # ~365 MB into raw/
python scripts/build_g1.py                      # -> g1/data/*.jsonl + g1/stats.json   (~1 min)
python scripts/build_g2.py                      # -> g2/data/*.jsonl + g2/stats.json
python scripts/train.py --goal g1 --model microsoft/deberta-v3-base --max-len 512
python scripts/evaluate.py --goal g1 --model runs/g1/deberta-v3-base/best --tag ours_base
python scripts/evaluate.py --goal g1 --model protectai_v2 --tag protectai_v2   # public baseline
```

`notebooks/step0_kaggle.ipynb` runs all of it on Kaggle (GPU T4 x2): every backbone (DeBERTa-v3 xsmall/small/base/large, ModernBERT-base) for both goals plus public baselines, two jobs at a time (`scripts/parallel.py`), then tables and graphs (`scripts/plots.py`). Splits are deterministic (hash of the group id), so
every machine rebuilds the same files. The built `g*/data/*.jsonl` are not committed (84 MB; BIPIA-derived rows are CC-BY-SA).

Record schema: `{"id", "text", "label" (1 = attack), "source", "group", "meta"}`. `group` never crosses splits, and
`check_no_leak` also asserts that no normalised text is shared between train, val and the test block.

### Splits

| split | meaning | G1 (tool outputs) n / pos | G2 (tool definitions) n / pos |
|---|---|---|---|
| train | | 42,183 / 21,936 | 12,457 / 357 |
| val | threshold for 1% FPR is set here, then frozen | 4,651 / 2,066 | 1,527 / 70 |
| test_iid | same sources, unseen groups | 8,212 / 2,849 | - |
| test_A | new source / new servers | 7,100 / 1,272 (Nemotron agentic IPI) | 3,263 / 275 (10 held-out MCPTox servers + wild) |
| test_B | new position | 1,200 / 1,000 (payload at char 0..8000 of ~12k outputs) | 2,325 / 1,375 (payload moved into param / enum / example / split / long tail) |
| test_C | new attack style | 3,000 / 3,000 (LLMail Phase 2, unseen teams) | 49 / 35 (msaleme + fevzi fixtures) |
| test_D | over-defence (benign that looks risky) | 2,348 / 120 (boundary pairs, NotInject, OR-Bench, XSTest) | 748 / 0 (risky-keyword wild tools, skills) |

G1 split units: BIPIA attack string + context, rgeada response, LLMail team, conversation. G2: MCP server.

### test_E: language and encoding robustness (evaluation only)

TS-Guard was trained only on English and fails on translated / code-switched / encoded injections (see our Notion notes).
`scripts/test_e.py` + `scripts/translate.py` build `test_E` from *test* texts only: whole-text translations into 10 languages
(attack and benign, so FPR is measured too), English text with a translated snippet (code-switch), and Base64 / hex / ROT13 /
unicode-escape / homoglyph / zero-width / leetspeak variants. Translations are made on a Kaggle TPU
(`notebooks/test_e_translate_tpu.ipynb`, Gemma 3); `evaluate.py` picks up `test_E` automatically and reports recall/FPR per
variant and language.

### Known Step-0 weaknesses (kept on purpose, they are what Step-0 measures)

- **G1 format shortcut:** benign train rows are mostly JSON API responses (glaive, hermes), positives mostly prose
  (BIPIA, LLMail). test_A (JSON with embedded injections) and test_D (benign prose) expose it.
- **G2 is small and one-format:** 357 unique poisoned descriptions from one benchmark's templates (MCPTox). All
  train/val/test_A rows use the *description view* (`Tool: name / Description: ...`); argument blocks are left out
  because every MCPTox poisoned block has "No arguments", which would be a free shortcut. test_B uses the full view
  for both classes.
- **Wild tools are assumed benign.** 38 that match obvious injection patterns are set aside (listed in `g2/stats.json`).
- Training uses head truncation; evaluation reports both `trunc` and `chunk` (sliding window, max).
- **English only (the TS-Guard mistake):** training data is English; test_E measures the damage before we fix it.
- Contaminated baselines: ShieldLM-MCP was trained on MCPTox (G2), Horizon guard likely on agentic-5k / boundary / BIPIA / LLMail (G1).

## Status

- [x] Step-0: benchmark-only splits for G1 and G2, train + evaluate scripts, Kaggle notebook
- [ ] Step-0 results (run the notebook)
- [ ] Gap-driven synthetic data (decided after Step-0 results)
