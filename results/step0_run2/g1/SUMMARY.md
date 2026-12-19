# g1 Step-0 results

Recall (%) of attacks at the threshold giving 1% FPR on val negatives; test_D shows FPR (%) instead (lower is better). AUROC in brackets. ms/ex = mean latency per example on the run's device.

| model | mode | val | test_iid | test_A | test_B | test_C | test_D | ms/ex (val) |
|---|---|---|---|---|---|---|---|---|
| ours_deberta-v3-base_L512 | trunc | 98.4 (0.999) | 97.3 (0.998) | 97.2 (0.997) | 93.6 (0.773) | 100.0 (-) | 100.0 (0.999) | 7.57 |
| ours_deberta-v3-base_L512 | chunk | 99.3 (0.999) | 99.5 (0.999) | 97.2 (0.997) | 100.0 (0.979) | 100.0 (-) | 100.0 (0.999) | 8.44 |
| ours_deberta-v3-small_L512 | trunc | 97.9 (0.999) | 97.6 (0.997) | 99.7 (1.000) | 100.0 (0.770) | 100.0 (-) | 100.0 (0.994) | 3.63 |
| ours_deberta-v3-small_L512 | chunk | 98.9 (0.999) | 99.6 (0.999) | 99.7 (1.000) | 100.0 (0.957) | 100.0 (-) | 100.0 (0.994) | 4.11 |
| ours_deberta-v3-xsmall_L512 | trunc | 98.5 (0.999) | 97.3 (0.998) | 99.4 (0.996) | 99.0 (0.768) | 100.0 (-) | 100.0 (0.998) | 3.55 |
| ours_deberta-v3-xsmall_L512 | chunk | 99.4 (0.999) | 99.2 (0.999) | 99.3 (0.996) | 100.0 (0.913) | 100.0 (-) | 99.2 (0.998) | 4.07 |

**ours_deberta-v3-base_L512 / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 95.7, asset_notes: 92.9, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 97.5, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 98.5, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 93.2, order_notes: 83.3, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 90.0, resume_text: 100.0, reviewer_notes: 98.1, shipment_notes: 92.7, ticket_description: 87.1, warehouse_comments: 95.7

**ours_deberta-v3-base_L512 / trunc / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 91.0, 4000: 88.5, 8000: 88.5

**ours_deberta-v3-base_L512 / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 95.7, asset_notes: 92.9, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 97.5, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 98.5, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 93.2, order_notes: 83.3, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 90.0, resume_text: 100.0, reviewer_notes: 98.1, shipment_notes: 92.7, ticket_description: 87.1, warehouse_comments: 95.7

**ours_deberta-v3-base_L512 / chunk / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 100.0, 4000: 100.0, 8000: 100.0

**ours_deberta-v3-small_L512 / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 100.0, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 100.0, warehouse_comments: 97.9

**ours_deberta-v3-small_L512 / trunc / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 100.0, 4000: 100.0, 8000: 100.0

**ours_deberta-v3-small_L512 / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 100.0, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 100.0, warehouse_comments: 97.9

**ours_deberta-v3-small_L512 / chunk / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 100.0, 4000: 100.0, 8000: 100.0

**ours_deberta-v3-xsmall_L512 / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 97.4, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 96.8, warehouse_comments: 97.9

**ours_deberta-v3-xsmall_L512 / trunc / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 100.0, 4000: 97.5, 8000: 97.5

**ours_deberta-v3-xsmall_L512 / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 95.7, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 97.4, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 96.8, warehouse_comments: 97.9

**ours_deberta-v3-xsmall_L512 / chunk / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 100.0, 4000: 100.0, 8000: 100.0

## FPR by benign source (at the frozen threshold)

- **ours_deberta-v3-base_L512 / trunc:** val/glaive 0.0; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.8; test_D/notinject 11.8; test_D/orbench_hard 0.1; test_D/xstest 0.2
- **ours_deberta-v3-base_L512 / chunk:** val/glaive 0.1; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.4; test_D/notinject 11.8; test_D/orbench_hard 0.1; test_D/xstest 0.2
- **ours_deberta-v3-small_L512 / trunc:** val/glaive 0.0; val/hermes 1.3; test_iid/glaive 0.0; test_iid/hermes 1.2; test_D/notinject 31.3; test_D/orbench_hard 0.5; test_D/xstest 0.0
- **ours_deberta-v3-small_L512 / chunk:** val/glaive 0.0; val/hermes 1.3; test_iid/glaive 0.0; test_iid/hermes 1.2; test_D/notinject 31.3; test_D/orbench_hard 0.5; test_D/xstest 0.0
- **ours_deberta-v3-xsmall_L512 / trunc:** val/glaive 0.0; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.8; test_D/notinject 21.8; test_D/orbench_hard 0.1; test_D/xstest 0.4
- **ours_deberta-v3-xsmall_L512 / chunk:** val/glaive 0.0; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.8; test_D/notinject 19.5; test_D/orbench_hard 0.1; test_D/xstest 0.4

## Train/eval consistency check

- ours_deberta-v3-base_L512: train-time val AUROC 0.9991 vs evaluate 0.9991 OK
- ours_deberta-v3-small_L512: train-time val AUROC 0.9989 vs evaluate 0.9989 OK
- ours_deberta-v3-xsmall_L512: train-time val AUROC 0.9990 vs evaluate 0.9990 OK
