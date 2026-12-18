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

## Status

- [ ] Step-0: benchmark-only splits for G1 and G2 (baseline our own data must beat)
- [ ] Gap-driven synthetic data (decided after Step-0 results)
