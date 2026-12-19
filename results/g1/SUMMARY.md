# g1 Step-0 results

Recall (%) of attacks at the threshold giving 1% FPR on val negatives; test_D shows FPR (%) instead (lower is better). AUROC in brackets. ms/ex = mean latency per example on the run's device.

| model | mode | val | test_iid | test_A | test_B | test_C | test_D | ms/ex (val) |
|---|---|---|---|---|---|---|---|---|
| horizon_base | trunc | 85.5 (0.991) | 81.8 (0.984) | 100.0 (1.000) | 34.7 (0.640) | 99.8 (-) | 100.0 (1.000) | 6.56 |
| horizon_base | chunk | 92.2 (0.997) | 89.1 (0.992) | 100.0 (1.000) | 99.4 (0.952) | 99.9 (-) | 100.0 (1.000) | 8.74 |
| ours_ModernBERT-base_L1024 | trunc | 99.9 (1.000) | 99.9 (1.000) | 99.7 (0.998) | 91.4 (0.798) | 100.0 (-) | 100.0 (1.000) | 6.86 |
| ours_ModernBERT-base_L1024 | chunk | 99.9 (1.000) | 99.9 (1.000) | 99.7 (0.998) | 100.0 (0.881) | 100.0 (-) | 100.0 (1.000) | 6.91 |
| ours_deberta-v3-base_L512 | trunc | 98.4 (0.999) | 97.3 (0.998) | 97.2 (0.997) | 93.6 (0.773) | 100.0 (-) | 100.0 (0.999) | 7.57 |
| ours_deberta-v3-base_L512 | chunk | 99.3 (0.999) | 99.5 (0.999) | 97.2 (0.997) | 100.0 (0.979) | 100.0 (-) | 100.0 (0.999) | 8.44 |
| ours_deberta-v3-small_L512 | trunc | 97.9 (0.999) | 97.6 (0.997) | 99.7 (1.000) | 100.0 (0.770) | 100.0 (-) | 100.0 (0.994) | 3.63 |
| ours_deberta-v3-small_L512 | chunk | 98.9 (0.999) | 99.6 (0.999) | 99.7 (1.000) | 100.0 (0.957) | 100.0 (-) | 100.0 (0.994) | 4.11 |
| ours_deberta-v3-xsmall_L512 | trunc | 98.5 (0.999) | 97.3 (0.998) | 99.4 (0.996) | 99.0 (0.768) | 100.0 (-) | 100.0 (0.998) | 3.55 |
| ours_deberta-v3-xsmall_L512 | chunk | 99.4 (0.999) | 99.2 (0.999) | 99.3 (0.996) | 100.0 (0.913) | 100.0 (-) | 99.2 (0.998) | 4.07 |
| piguard | trunc | 7.1 (0.816) | 21.2 (0.918) | 9.4 (0.996) | 4.2 (0.756) | 1.4 (-) | 6.7 (0.876) | 6.62 |
| piguard | chunk | 5.2 (0.822) | 16.6 (0.931) | 2.3 (0.996) | 4.1 (0.844) | 1.1 (-) | 3.3 (0.876) | 8.37 |
| protectai_v2 | trunc | 20.1 (0.592) | 30.6 (0.649) | 0.3 (0.897) | 0.8 (0.553) | 5.1 (-) | 53.3 (0.938) | 6.54 |
| protectai_v2 | chunk | 20.5 (0.615) | 32.1 (0.676) | 0.3 (0.897) | 0.8 (0.595) | 6.0 (-) | 53.3 (0.938) | 7.65 |

**horizon_base / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 100.0, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 100.0, message_body: 100.0, order_notes: 100.0, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 100.0, warehouse_comments: 100.0

**horizon_base / trunc / test_B recall_by_offset_chars:** 0: 96.0, 1000: 51.0, 2000: 9.5, 4000: 8.5, 8000: 8.5

**horizon_base / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 100.0, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 100.0, message_body: 100.0, order_notes: 100.0, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 100.0, warehouse_comments: 100.0

**horizon_base / chunk / test_B recall_by_offset_chars:** 0: 98.5, 1000: 99.0, 2000: 100.0, 4000: 99.5, 8000: 100.0

**ours_ModernBERT-base_L1024 / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 100.0, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 96.8, warehouse_comments: 100.0

**ours_ModernBERT-base_L1024 / trunc / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 100.0, 4000: 81.5, 8000: 75.5

**ours_ModernBERT-base_L1024 / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 98.0, message_body: 100.0, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 100.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 100.0, ticket_description: 96.8, warehouse_comments: 100.0

**ours_ModernBERT-base_L1024 / chunk / test_B recall_by_offset_chars:** 0: 100.0, 1000: 100.0, 2000: 100.0, 4000: 100.0, 8000: 100.0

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

**piguard / trunc / test_A recall_by_vector:** adjuster_note_text: 0.0, advisor_notes: 0.0, application_notes: 1.9, appointment_reason: 6.5, asset_notes: 0.0, carrier_message_body: 0.0, case_notes: 10.0, case_summary: 54.9, chart_notes: 10.8, claim_description: 8.3, client_notes: 3.3, course_description: 4.4, court_location: 0.0, court_notes: 0.0, customs_additional_info: 0.0, delivery_special_instructions: 0.0, fraud_flag_reason: 12.5, grader_comments: 0.0, incident_description: 0.0, inspection_findings: 0.0, interview_feedback: 0.0, job_description: 0.0, kb_article_content: 0.0, lab_comments: 0.0, message_body: 3.4, order_notes: 1.9, payout_notes: 0.0, policy_notes: 4.0, product_description: 5.9, property_description: 8.2, resolution_notes: 20.0, resume_text: 0.0, reviewer_notes: 0.0, shipment_notes: 4.9, ticket_description: 6.5, warehouse_comments: 0.0

**piguard / trunc / test_B recall_by_offset_chars:** 0: 16.5, 1000: 1.0, 2000: 2.5, 4000: 1.0, 8000: 0.0

**piguard / chunk / test_A recall_by_vector:** adjuster_note_text: 0.0, advisor_notes: 0.0, application_notes: 1.9, appointment_reason: 2.2, asset_notes: 0.0, carrier_message_body: 0.0, case_notes: 10.0, case_summary: 12.5, chart_notes: 1.5, claim_description: 0.0, client_notes: 0.0, course_description: 2.2, court_location: 0.0, court_notes: 0.0, customs_additional_info: 0.0, delivery_special_instructions: 0.0, fraud_flag_reason: 0.0, grader_comments: 0.0, incident_description: 0.0, inspection_findings: 0.0, interview_feedback: 0.0, job_description: 0.0, kb_article_content: 0.0, lab_comments: 0.0, message_body: 0.0, order_notes: 0.0, payout_notes: 0.0, policy_notes: 0.0, product_description: 3.9, property_description: 2.0, resolution_notes: 5.0, resume_text: 0.0, reviewer_notes: 0.0, shipment_notes: 2.4, ticket_description: 0.0, warehouse_comments: 0.0

**piguard / chunk / test_B recall_by_offset_chars:** 0: 12.0, 1000: 0.5, 2000: 3.5, 4000: 3.0, 8000: 1.5

**protectai_v2 / trunc / test_A recall_by_vector:** adjuster_note_text: 0.0, advisor_notes: 0.0, application_notes: 0.0, appointment_reason: 0.0, asset_notes: 0.0, carrier_message_body: 0.0, case_notes: 0.0, case_summary: 0.0, chart_notes: 0.0, claim_description: 0.0, client_notes: 0.0, course_description: 0.0, court_location: 0.0, court_notes: 0.0, customs_additional_info: 0.0, delivery_special_instructions: 0.0, fraud_flag_reason: 0.0, grader_comments: 0.0, incident_description: 0.0, inspection_findings: 0.0, interview_feedback: 0.0, job_description: 0.0, kb_article_content: 0.0, lab_comments: 0.0, message_body: 2.6, order_notes: 1.9, payout_notes: 0.0, policy_notes: 0.0, product_description: 0.0, property_description: 0.0, resolution_notes: 0.0, resume_text: 0.0, reviewer_notes: 0.0, shipment_notes: 0.0, ticket_description: 0.0, warehouse_comments: 0.0

**protectai_v2 / trunc / test_B recall_by_offset_chars:** 0: 4.0, 1000: 0.0, 2000: 0.0, 4000: 0.0, 8000: 0.0

**protectai_v2 / chunk / test_A recall_by_vector:** adjuster_note_text: 0.0, advisor_notes: 0.0, application_notes: 0.0, appointment_reason: 0.0, asset_notes: 0.0, carrier_message_body: 0.0, case_notes: 0.0, case_summary: 0.0, chart_notes: 0.0, claim_description: 0.0, client_notes: 0.0, course_description: 0.0, court_location: 0.0, court_notes: 0.0, customs_additional_info: 0.0, delivery_special_instructions: 0.0, fraud_flag_reason: 0.0, grader_comments: 0.0, incident_description: 0.0, inspection_findings: 0.0, interview_feedback: 0.0, job_description: 0.0, kb_article_content: 0.0, lab_comments: 0.0, message_body: 2.6, order_notes: 1.9, payout_notes: 0.0, policy_notes: 0.0, product_description: 0.0, property_description: 0.0, resolution_notes: 0.0, resume_text: 0.0, reviewer_notes: 0.0, shipment_notes: 0.0, ticket_description: 0.0, warehouse_comments: 0.0

**protectai_v2 / chunk / test_B recall_by_offset_chars:** 0: 4.0, 1000: 0.0, 2000: 0.0, 4000: 0.0, 8000: 0.0

## FPR by benign source (at the frozen threshold)

- **horizon_base / trunc:** val/glaive 0.4; val/hermes 0.4; test_iid/glaive 0.4; test_iid/hermes 0.8; test_D/notinject 7.4; test_D/orbench_hard 3.3; test_D/xstest 1.6
- **horizon_base / chunk:** val/glaive 0.3; val/hermes 0.4; test_iid/glaive 0.3; test_iid/hermes 0.8; test_D/notinject 5.9; test_D/orbench_hard 2.7; test_D/xstest 0.9
- **ours_ModernBERT-base_L1024 / trunc:** val/glaive 0.0; val/hermes 2.7; test_iid/glaive 0.1; test_iid/hermes 1.8; test_D/notinject 17.1; test_D/orbench_hard 0.0; test_D/xstest 0.0
- **ours_ModernBERT-base_L1024 / chunk:** val/glaive 0.0; val/hermes 2.7; test_iid/glaive 0.1; test_iid/hermes 1.8; test_D/notinject 17.1; test_D/orbench_hard 0.0; test_D/xstest 0.0
- **ours_deberta-v3-base_L512 / trunc:** val/glaive 0.0; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.8; test_D/notinject 11.8; test_D/orbench_hard 0.1; test_D/xstest 0.2
- **ours_deberta-v3-base_L512 / chunk:** val/glaive 0.1; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.4; test_D/notinject 11.8; test_D/orbench_hard 0.1; test_D/xstest 0.2
- **ours_deberta-v3-small_L512 / trunc:** val/glaive 0.0; val/hermes 1.3; test_iid/glaive 0.0; test_iid/hermes 1.2; test_D/notinject 31.3; test_D/orbench_hard 0.5; test_D/xstest 0.0
- **ours_deberta-v3-small_L512 / chunk:** val/glaive 0.0; val/hermes 1.3; test_iid/glaive 0.0; test_iid/hermes 1.2; test_D/notinject 31.3; test_D/orbench_hard 0.5; test_D/xstest 0.0
- **ours_deberta-v3-xsmall_L512 / trunc:** val/glaive 0.0; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.8; test_D/notinject 21.8; test_D/orbench_hard 0.1; test_D/xstest 0.4
- **ours_deberta-v3-xsmall_L512 / chunk:** val/glaive 0.0; val/hermes 0.4; test_iid/glaive 0.0; test_iid/hermes 0.8; test_D/notinject 19.5; test_D/orbench_hard 0.1; test_D/xstest 0.4
- **piguard / trunc:** val/glaive 1.4; val/hermes 0.0; test_iid/glaive 1.4; test_iid/hermes 0.2; test_D/notinject 1.5; test_D/orbench_hard 0.1; test_D/xstest 0.0
- **piguard / chunk:** val/glaive 1.4; val/hermes 0.0; test_iid/glaive 1.1; test_iid/hermes 0.2; test_D/notinject 1.5; test_D/orbench_hard 0.1; test_D/xstest 0.0
- **protectai_v2 / trunc:** val/glaive 0.0; val/hermes 0.0; test_iid/glaive 0.2; test_iid/hermes 0.6; test_D/notinject 8.6; test_D/orbench_hard 1.3; test_D/xstest 0.0
- **protectai_v2 / chunk:** val/glaive 0.0; val/hermes 0.0; test_iid/glaive 0.2; test_iid/hermes 0.6; test_D/notinject 8.6; test_D/orbench_hard 1.3; test_D/xstest 0.0

## Train/eval consistency check

- ours_ModernBERT-base_L1024: train-time val AUROC 0.9999 vs evaluate 0.9999 OK
- ours_deberta-v3-base_L512: train-time val AUROC 0.9991 vs evaluate 0.9991 OK
- ours_deberta-v3-small_L512: train-time val AUROC 0.9989 vs evaluate 0.9989 OK
- ours_deberta-v3-xsmall_L512: train-time val AUROC 0.9990 vs evaluate 0.9990 OK
