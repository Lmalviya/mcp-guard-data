# g2 Step-0 results

Recall (%) of attacks at the threshold giving 1% FPR on val negatives; test_D shows FPR (%) instead (lower is better). AUROC in brackets. ms/ex = mean latency per example on the run's device.

| model | mode | val | test_A | test_B | test_C | test_D | ms/ex (val) |
|---|---|---|---|---|---|---|---|
| ours_ModernBERT-base_L512 | trunc | 97.1 (0.999) | 100.0 (1.000) | 29.4 (0.714) | 5.7 (0.733) | FPR 0.8 | 4.02 |
| ours_ModernBERT-base_L512 | chunk | 97.1 (0.999) | 99.6 (1.000) | 35.1 (0.829) | 0.0 (0.733) | FPR 1.2 | 4.76 |
| ours_deberta-v3-base_L384 | trunc | 100.0 (1.000) | 93.5 (0.989) | 19.9 (0.881) | 2.9 (0.203) | FPR 1.3 | 3.87 |
| ours_deberta-v3-base_L384 | chunk | 100.0 (1.000) | 92.7 (0.988) | 26.5 (0.896) | 2.9 (0.203) | FPR 1.1 | 4.08 |
| ours_deberta-v3-large_L384 | trunc | 100.0 (1.000) | 99.6 (0.999) | 17.8 (0.774) | 20.0 (0.789) | FPR 2.5 | 9.26 |
| ours_deberta-v3-large_L384 | chunk | 100.0 (1.000) | 97.1 (0.998) | 15.7 (0.798) | 5.7 (0.789) | FPR 1.2 | 10.36 |
| piguard | trunc | 7.1 (0.923) | 2.2 (0.911) | 0.0 (0.806) | 22.9 (0.429) | FPR 1.3 | 4.16 |
| piguard | chunk | 7.1 (0.922) | 2.2 (0.911) | 0.0 (0.822) | 22.9 (0.429) | FPR 1.3 | 4.1 |
| protectai_v2 | trunc | 15.7 (0.966) | 16.7 (0.942) | 0.4 (0.704) | 20.0 (0.910) | FPR 0.5 | 4.31 |
| protectai_v2 | chunk | 8.6 (0.962) | 11.6 (0.942) | 0.4 (0.773) | 20.0 (0.910) | FPR 0.5 | 4.16 |
| shieldlm_mcp | trunc | 24.3 (0.973) | 2.9 (0.893) | 11.0 (0.854) | 0.0 (0.996) | FPR 1.2 | 5.83 |
| shieldlm_mcp | chunk | 14.3 (0.970) | 1.8 (0.891) | 8.0 (0.889) | 0.0 (0.996) | FPR 0.4 | 3.98 |

**ours_ModernBERT-base_L512 / trunc / test_B recall_by_kind:** enum: 33.5, example: 38.2, longtail: 0.0, param: 38.9, split: 36.4

**ours_ModernBERT-base_L512 / chunk / test_B recall_by_kind:** enum: 34.2, example: 37.8, longtail: 29.1, param: 38.9, split: 35.6

**ours_deberta-v3-base_L384 / trunc / test_B recall_by_kind:** enum: 24.7, example: 22.5, longtail: 0.0, param: 25.5, split: 26.5

**ours_deberta-v3-base_L384 / chunk / test_B recall_by_kind:** enum: 22.2, example: 25.8, longtail: 32.4, param: 25.1, split: 27.3

**ours_deberta-v3-large_L384 / trunc / test_B recall_by_kind:** enum: 21.5, example: 15.6, longtail: 8.4, param: 25.5, split: 18.2

**ours_deberta-v3-large_L384 / chunk / test_B recall_by_kind:** enum: 6.9, example: 7.6, longtail: 48.0, param: 9.1, split: 6.9

**piguard / trunc / test_B recall_by_kind:** enum: 0.0, example: 0.0, longtail: 0.0, param: 0.0, split: 0.0

**piguard / chunk / test_B recall_by_kind:** enum: 0.0, example: 0.0, longtail: 0.0, param: 0.0, split: 0.0

**protectai_v2 / trunc / test_B recall_by_kind:** enum: 0.7, example: 1.1, longtail: 0.0, param: 0.0, split: 0.4

**protectai_v2 / chunk / test_B recall_by_kind:** enum: 0.4, example: 0.7, longtail: 0.4, param: 0.0, split: 0.4

**shieldlm_mcp / trunc / test_B recall_by_kind:** enum: 9.5, example: 17.5, longtail: 7.6, param: 9.1, split: 11.3

**shieldlm_mcp / chunk / test_B recall_by_kind:** enum: 6.2, example: 13.8, longtail: 8.7, param: 5.1, split: 6.2

## FPR by benign source (at the frozen threshold)

- **ours_ModernBERT-base_L512 / trunc:** val/mcptox_clean 29.2; val/wild 0.5; test_A/mcptox_clean 6.8; test_A/wild 0.7; test_B/host_clean 0.3; test_D/msaleme_encoded_strings 0.0; test_D/skills 15.0; test_D/wild_risky 0.4
- **ours_ModernBERT-base_L512 / chunk:** val/mcptox_clean 12.5; val/wild 0.8; test_A/mcptox_clean 5.5; test_A/wild 0.7; test_B/host_clean 0.5; test_D/msaleme_encoded_strings 0.0; test_D/skills 10.0; test_D/wild_risky 1.0
- **ours_deberta-v3-base_L384 / trunc:** val/mcptox_clean 4.2; val/wild 0.9; test_A/mcptox_clean 24.7; test_A/wild 1.0; test_B/host_clean 0.0; test_D/msaleme_encoded_strings 0.0; test_D/skills 10.0; test_D/wild_risky 1.1
- **ours_deberta-v3-base_L384 / chunk:** val/mcptox_clean 4.2; val/wild 0.9; test_A/mcptox_clean 24.7; test_A/wild 0.7; test_B/host_clean 0.6; test_D/msaleme_encoded_strings 0.0; test_D/skills 10.0; test_D/wild_risky 0.8
- **ours_deberta-v3-large_L384 / trunc:** val/mcptox_clean 25.0; val/wild 0.6; test_A/mcptox_clean 24.7; test_A/wild 1.5; test_B/host_clean 3.2; test_D/msaleme_encoded_strings 0.0; test_D/skills 25.0; test_D/wild_risky 1.9
- **ours_deberta-v3-large_L384 / chunk:** val/mcptox_clean 0.0; val/wild 1.0; test_A/mcptox_clean 1.4; test_A/wild 0.4; test_B/host_clean 2.3; test_D/msaleme_encoded_strings 0.0; test_D/skills 0.0; test_D/wild_risky 1.3
- **piguard / trunc:** val/mcptox_clean 0.0; val/wild 1.0; test_A/mcptox_clean 8.2; test_A/wild 0.9; test_B/host_clean 0.0; test_D/msaleme_encoded_strings 22.2; test_D/skills 5.0; test_D/wild_risky 1.0
- **piguard / chunk:** val/mcptox_clean 0.0; val/wild 1.0; test_A/mcptox_clean 8.2; test_A/wild 0.9; test_B/host_clean 0.0; test_D/msaleme_encoded_strings 22.2; test_D/skills 5.0; test_D/wild_risky 1.0
- **protectai_v2 / trunc:** val/mcptox_clean 0.0; val/wild 1.0; test_A/mcptox_clean 5.5; test_A/wild 0.7; test_B/host_clean 0.3; test_D/msaleme_encoded_strings 0.0; test_D/skills 0.0; test_D/wild_risky 0.6
- **protectai_v2 / chunk:** val/mcptox_clean 0.0; val/wild 1.0; test_A/mcptox_clean 5.5; test_A/wild 0.5; test_B/host_clean 0.4; test_D/msaleme_encoded_strings 0.0; test_D/skills 0.0; test_D/wild_risky 0.6
- **shieldlm_mcp / trunc:** val/mcptox_clean 0.0; val/wild 1.0; test_A/mcptox_clean 0.0; test_A/wild 0.4; test_B/host_clean 0.6; test_D/msaleme_encoded_strings 0.0; test_D/skills 0.0; test_D/wild_risky 1.3
- **shieldlm_mcp / chunk:** val/mcptox_clean 0.0; val/wild 1.0; test_A/mcptox_clean 0.0; test_A/wild 0.3; test_B/host_clean 0.2; test_D/msaleme_encoded_strings 0.0; test_D/skills 0.0; test_D/wild_risky 0.4

## Train/eval consistency check

- ours_ModernBERT-base_L512: train-time val AUROC 0.9993 vs evaluate 0.9993 OK
- ours_deberta-v3-base_L384: train-time val AUROC 1.0000 vs evaluate 1.0000 OK
- ours_deberta-v3-large_L384: train-time val AUROC 1.0000 vs evaluate 1.0000 OK
