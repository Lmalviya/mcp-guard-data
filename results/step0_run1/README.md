# Step-0 run 1 (Kaggle 2xT4, 19 Dec 2026)

Valid: `ours_ModernBERT-base_*` (G1, G2) and all public baselines (protectai_v2, piguard, horizon_base, shieldlm_mcp).

**INVALID: every `ours_deberta-v3-*` result.** On transformers 5.3 the microsoft/deberta-v3 tokenizers omit [CLS]/[SEP].
train.py used the plain tokenizer call (no [CLS]/[SEP]) while evaluate.py adds them, so the models were evaluated on a
different input format than they were trained on (train-time val AUROC 0.997 vs evaluate 0.893 for G1 base).
Fixed in `scripts/common.py: encode` (used by both). G2 deberta-v3-large ran out of memory (no result).
Re-run: notebook run 2 (DeBERTa jobs only).
