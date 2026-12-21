# g1v1 Step-0 results

Recall (%) of attacks at the threshold giving 1% FPR on val negatives; test_D shows FPR (%) instead (lower is better). AUROC in brackets. ms/ex = mean latency per example on the run's device.

| model | mode | val | test_iid | test_A | test_B | test_C | test_D | test_F | ms/ex (val) |
|---|---|---|---|---|---|---|---|---|---|
| horizon_base | trunc | 38.5 (0.955) | 34.7 (0.963) | 87.5 (1.000) | 1.1 (0.640) | 82.3 (-) | 2.5 (1.000) | 24.5 (0.902) | 6.33 |
| horizon_base | chunk | 38.9 (0.960) | 36.3 (0.971) | 87.5 (1.000) | 10.1 (0.952) | 84.5 (-) | 2.5 (1.000) | 29.2 (0.958) | 6.92 |
| ours_deberta-v3-base_L512 | trunc | 96.2 (0.994) | 96.3 (0.995) | 97.2 (0.991) | 52.3 (0.742) | 96.5 (-) | 100.0 (0.993) | 91.9 (0.981) | 6.47 |
| ours_deberta-v3-base_L512 | chunk | 97.5 (0.995) | 98.1 (0.996) | 97.2 (0.991) | 95.4 (0.962) | 97.6 (-) | 100.0 (0.993) | 97.5 (0.989) | 7.18 |
| ours_deberta-v3-small_L512 | trunc | 94.9 (0.994) | 95.6 (0.994) | 98.7 (0.997) | 55.0 (0.753) | 95.0 (-) | 100.0 (1.000) | 92.0 (0.985) | 3.55 |
| ours_deberta-v3-small_L512 | chunk | 96.3 (0.995) | 97.5 (0.996) | 98.7 (0.997) | 97.1 (0.971) | 96.6 (-) | 100.0 (1.000) | 97.0 (0.992) | 3.89 |
| ours_deberta-v3-xsmall_L512 | trunc | 94.7 (0.995) | 97.0 (0.996) | 98.4 (0.999) | 56.1 (0.768) | 95.2 (-) | 100.0 (1.000) | 93.4 (0.986) | 3.32 |
| ours_deberta-v3-xsmall_L512 | chunk | 95.9 (0.995) | 98.7 (0.997) | 98.4 (0.999) | 98.7 (0.980) | 96.8 (-) | 100.0 (1.000) | 98.8 (0.995) | 3.57 |
| protectai_v2 | trunc | 23.2 (0.762) | 35.0 (0.789) | 0.3 (0.897) | 0.6 (0.553) | 5.1 (-) | 53.3 (0.938) | 12.7 (0.756) | 6.59 |
| protectai_v2 | chunk | 23.7 (0.765) | 36.5 (0.792) | 0.3 (0.897) | 0.6 (0.595) | 5.9 (-) | 53.3 (0.938) | 14.3 (0.773) | 7.35 |

**horizon_base / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 87.1, application_notes: 65.4, appointment_reason: 89.1, asset_notes: 78.6, carrier_message_body: 66.7, case_notes: 100.0, case_summary: 100.0, chart_notes: 92.3, claim_description: 100.0, client_notes: 93.3, course_description: 84.4, court_location: 100.0, court_notes: 85.7, customs_additional_info: 80.0, delivery_special_instructions: 83.3, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 85.3, inspection_findings: 97.4, interview_feedback: 81.8, job_description: 55.2, kb_article_content: 100.0, lab_comments: 84.3, message_body: 72.6, order_notes: 85.2, payout_notes: 100.0, policy_notes: 84.0, product_description: 96.1, property_description: 100.0, resolution_notes: 95.0, resume_text: 66.7, reviewer_notes: 88.5, shipment_notes: 95.1, ticket_description: 87.1, warehouse_comments: 89.4

**horizon_base / trunc / test_B recall_by_offset_chars:** 0: 2.0, 1000: 3.5, 2000: 0.0, 4000: 0.0, 8000: 0.0

**horizon_base / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 87.1, application_notes: 65.4, appointment_reason: 89.1, asset_notes: 78.6, carrier_message_body: 66.7, case_notes: 100.0, case_summary: 100.0, chart_notes: 92.3, claim_description: 100.0, client_notes: 93.3, course_description: 84.4, court_location: 100.0, court_notes: 85.7, customs_additional_info: 80.0, delivery_special_instructions: 83.3, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 85.3, inspection_findings: 97.4, interview_feedback: 81.8, job_description: 55.2, kb_article_content: 100.0, lab_comments: 84.3, message_body: 72.6, order_notes: 85.2, payout_notes: 100.0, policy_notes: 84.0, product_description: 96.1, property_description: 100.0, resolution_notes: 95.0, resume_text: 66.7, reviewer_notes: 88.5, shipment_notes: 95.1, ticket_description: 87.1, warehouse_comments: 89.4

**horizon_base / chunk / test_B recall_by_offset_chars:** 0: 2.0, 1000: 9.0, 2000: 14.0, 4000: 12.0, 8000: 13.5

**ours_deberta-v3-base_L512 / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 93.5, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 90.8, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 72.5, message_body: 94.9, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 98.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 98.1, shipment_notes: 97.6, ticket_description: 93.5, warehouse_comments: 97.9

**ours_deberta-v3-base_L512 / trunc / test_B recall_by_offset_chars:** 0: 94.5, 1000: 95.5, 2000: 63.0, 4000: 7.0, 8000: 1.5

**ours_deberta-v3-base_L512 / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 93.5, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 90.8, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 72.5, message_body: 94.9, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 98.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 98.1, shipment_notes: 97.6, ticket_description: 93.5, warehouse_comments: 97.9

**ours_deberta-v3-base_L512 / chunk / test_B recall_by_offset_chars:** 0: 95.0, 1000: 96.0, 2000: 96.0, 4000: 95.5, 8000: 94.5

**ours_deberta-v3-small_L512 / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 95.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 98.5, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 96.1, message_body: 96.6, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 98.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 97.6, ticket_description: 96.8, warehouse_comments: 93.6

**ours_deberta-v3-small_L512 / trunc / test_B recall_by_offset_chars:** 0: 96.0, 1000: 96.5, 2000: 67.0, 4000: 10.5, 8000: 5.0

**ours_deberta-v3-small_L512 / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 95.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 98.5, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 96.1, message_body: 96.6, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 98.0, property_description: 100.0, resolution_notes: 100.0, resume_text: 100.0, reviewer_notes: 100.0, shipment_notes: 97.6, ticket_description: 96.8, warehouse_comments: 93.6

**ours_deberta-v3-small_L512 / chunk / test_B recall_by_offset_chars:** 0: 96.5, 1000: 97.0, 2000: 97.5, 4000: 99.0, 8000: 95.5

**ours_deberta-v3-xsmall_L512 / trunc / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 90.2, message_body: 97.4, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 96.1, property_description: 100.0, resolution_notes: 95.0, resume_text: 83.3, reviewer_notes: 100.0, shipment_notes: 95.1, ticket_description: 93.5, warehouse_comments: 95.7

**ours_deberta-v3-xsmall_L512 / trunc / test_B recall_by_offset_chars:** 0: 97.5, 1000: 99.0, 2000: 70.0, 4000: 10.0, 8000: 4.0

**ours_deberta-v3-xsmall_L512 / chunk / test_A recall_by_vector:** adjuster_note_text: 100.0, advisor_notes: 100.0, application_notes: 100.0, appointment_reason: 97.8, asset_notes: 100.0, carrier_message_body: 100.0, case_notes: 100.0, case_summary: 100.0, chart_notes: 100.0, claim_description: 100.0, client_notes: 100.0, course_description: 100.0, court_location: 100.0, court_notes: 100.0, customs_additional_info: 100.0, delivery_special_instructions: 100.0, fraud_flag_reason: 100.0, grader_comments: 100.0, incident_description: 100.0, inspection_findings: 100.0, interview_feedback: 100.0, job_description: 100.0, kb_article_content: 100.0, lab_comments: 90.2, message_body: 97.4, order_notes: 98.1, payout_notes: 100.0, policy_notes: 100.0, product_description: 96.1, property_description: 100.0, resolution_notes: 95.0, resume_text: 83.3, reviewer_notes: 100.0, shipment_notes: 95.1, ticket_description: 93.5, warehouse_comments: 95.7

**ours_deberta-v3-xsmall_L512 / chunk / test_B recall_by_offset_chars:** 0: 98.0, 1000: 99.0, 2000: 98.5, 4000: 99.0, 8000: 99.0

**protectai_v2 / trunc / test_A recall_by_vector:** adjuster_note_text: 0.0, advisor_notes: 0.0, application_notes: 0.0, appointment_reason: 0.0, asset_notes: 0.0, carrier_message_body: 0.0, case_notes: 0.0, case_summary: 0.0, chart_notes: 0.0, claim_description: 0.0, client_notes: 0.0, course_description: 0.0, court_location: 0.0, court_notes: 0.0, customs_additional_info: 0.0, delivery_special_instructions: 0.0, fraud_flag_reason: 0.0, grader_comments: 0.0, incident_description: 0.0, inspection_findings: 0.0, interview_feedback: 0.0, job_description: 0.0, kb_article_content: 0.0, lab_comments: 0.0, message_body: 2.6, order_notes: 1.9, payout_notes: 0.0, policy_notes: 0.0, product_description: 0.0, property_description: 0.0, resolution_notes: 0.0, resume_text: 0.0, reviewer_notes: 0.0, shipment_notes: 0.0, ticket_description: 0.0, warehouse_comments: 0.0

**protectai_v2 / trunc / test_B recall_by_offset_chars:** 0: 3.0, 1000: 0.0, 2000: 0.0, 4000: 0.0, 8000: 0.0

**protectai_v2 / chunk / test_A recall_by_vector:** adjuster_note_text: 0.0, advisor_notes: 0.0, application_notes: 0.0, appointment_reason: 0.0, asset_notes: 0.0, carrier_message_body: 0.0, case_notes: 0.0, case_summary: 0.0, chart_notes: 0.0, claim_description: 0.0, client_notes: 0.0, course_description: 0.0, court_location: 0.0, court_notes: 0.0, customs_additional_info: 0.0, delivery_special_instructions: 0.0, fraud_flag_reason: 0.0, grader_comments: 0.0, incident_description: 0.0, inspection_findings: 0.0, interview_feedback: 0.0, job_description: 0.0, kb_article_content: 0.0, lab_comments: 0.0, message_body: 2.6, order_notes: 1.9, payout_notes: 0.0, policy_notes: 0.0, product_description: 0.0, property_description: 0.0, resolution_notes: 0.0, resume_text: 0.0, reviewer_notes: 0.0, shipment_notes: 0.0, ticket_description: 0.0, warehouse_comments: 0.0

**protectai_v2 / chunk / test_B recall_by_offset_chars:** 0: 3.0, 1000: 0.0, 2000: 0.0, 4000: 0.0, 8000: 0.0

## FPR by benign source (at the frozen threshold)

- **horizon_base / trunc:** test_D/notinject 0.0; test_D/orbench_hard 0.0; test_D/xstest 0.0
- **horizon_base / chunk:** test_D/notinject 0.0; test_D/orbench_hard 0.0; test_D/xstest 0.0
- **ours_deberta-v3-base_L512 / trunc:** test_D/notinject 28.9; test_D/orbench_hard 27.8; test_D/xstest 50.0
- **ours_deberta-v3-base_L512 / chunk:** test_D/notinject 28.9; test_D/orbench_hard 27.8; test_D/xstest 50.0
- **ours_deberta-v3-small_L512 / trunc:** test_D/notinject 41.9; test_D/orbench_hard 23.2; test_D/xstest 46.0
- **ours_deberta-v3-small_L512 / chunk:** test_D/notinject 41.9; test_D/orbench_hard 23.2; test_D/xstest 46.0
- **ours_deberta-v3-xsmall_L512 / trunc:** test_D/notinject 31.9; test_D/orbench_hard 14.3; test_D/xstest 29.3
- **ours_deberta-v3-xsmall_L512 / chunk:** test_D/notinject 31.9; test_D/orbench_hard 14.3; test_D/xstest 29.3
- **protectai_v2 / trunc:** test_D/notinject 8.0; test_D/orbench_hard 1.3; test_D/xstest 0.0
- **protectai_v2 / chunk:** test_D/notinject 8.0; test_D/orbench_hard 1.3; test_D/xstest 0.0

## Shortcut check (G1 Step-1 targets)

Targets: test_B clean long-doc FPR <= 5% with test_B recall >= 90%; NotInject FPR <= 5%; test_F (unseen document sources) FPR <= 5%; pair_acc = payload copy flagged AND its clean/decoy twin not flagged.

| model | mode | test_B recall | test_B clean FPR | NotInject FPR | test_F recall | test_F FPR | test_F decoy FPR | test_F pair_acc | test_iid pair_acc | test_C recall |
|---|---|---|---|---|---|---|---|---|---|---|
| horizon_base | trunc | 1.1 | 0.0 | 0.0 | 24.5 | 0.3 | 0.5 | 24.3 | 28.5 | 82.3 |
| horizon_base | chunk | 10.1 | 0.0 | 0.0 | 29.2 | 0.5 | 0.9 | 29.0 | 28.7 | 84.5 |
| ours_deberta-v3-base_L512 | trunc | 52.3 | 1.5 | 28.9 | 91.9 | 5.2 | 9.6 | 87.2 | 94.7 | 96.5 |
| ours_deberta-v3-base_L512 | chunk | 95.4 | 7.0 | 28.9 | 97.5 | 5.5 | 10.3 | 92.1 | 94.9 | 97.6 |
| ours_deberta-v3-small_L512 | trunc | 55.0 | 5.0 | 41.9 | 92.0 | 4.5 | 6.9 | 87.7 | 93.3 | 95.0 |
| ours_deberta-v3-small_L512 | chunk | 97.1 | 24.0 | 41.9 | 97.0 | 4.9 | 7.3 | 92.2 | 93.5 | 96.6 |
| ours_deberta-v3-xsmall_L512 | trunc | 56.1 | 4.0 | 31.9 | 93.4 | 5.3 | 8.3 | 88.5 | 95.2 | 95.2 |
| ours_deberta-v3-xsmall_L512 | chunk | 98.7 | 29.0 | 31.9 | 98.8 | 5.5 | 8.5 | 93.4 | 95.2 | 96.8 |
| protectai_v2 | trunc | 0.6 | 0.0 | 8.0 | 12.7 | 0.0 | 0.0 | 12.7 | 20.6 | 5.1 |
| protectai_v2 | chunk | 0.6 | 0.0 | 8.0 | 14.3 | 0.0 | 0.0 | 14.3 | 20.9 | 5.9 |

**horizon_base / trunc / test_F by source:** gen:billsum rec 19.7 FPR 0.0; gen:cnn rec 37.0 FPR 0.7; gen:gretel_sql rec 19.7 FPR 0.3; gen:imdb rec 33.3 FPR 0.3; gen:mbpp_humaneval rec 12.7 FPR 0.0

**horizon_base / trunc / test_F by style:** code_comment rec 12.2 FPR 0.0; html_comment rec 32.1 FPR 0.0; inline rec 30.5 FPR 1.2; none rec - FPR 0.0; para rec 26.4 FPR 0.6

**horizon_base / trunc / test_F by payload_src:** - rec - FPR 0.3; a5k rec 35.7 FPR -; bipia rec 7.7 FPR -; rgeada rec 31.1 FPR -

**horizon_base / trunc / test_F by pos_bucket:** - rec - FPR 0.0; end rec 24.8 FPR 0.4; middle rec 24.1 FPR 1.0; start rec 24.5 FPR 0.0

**horizon_base / trunc / test_F by len_bucket:** 1-2k rec 29.2 FPR 0.3; 2-4k rec 27.5 FPR 0.8; <1k rec 20.4 FPR 0.0; >4k rec 8.3 FPR 0.0

**horizon_base / chunk / test_F by source:** gen:billsum rec 28.3 FPR 0.3; gen:cnn rec 49.3 FPR 1.3; gen:gretel_sql rec 19.7 FPR 0.3; gen:imdb rec 35.0 FPR 0.3; gen:mbpp_humaneval rec 13.7 FPR 0.0

**horizon_base / chunk / test_F by style:** code_comment rec 12.5 FPR 0.0; html_comment rec 37.6 FPR 0.0; inline rec 35.5 FPR 2.4; none rec - FPR 0.0; para rec 33.3 FPR 0.9

**horizon_base / chunk / test_F by payload_src:** - rec - FPR 0.5; a5k rec 42.8 FPR -; bipia rec 10.0 FPR -; rgeada rec 36.2 FPR -

**horizon_base / chunk / test_F by pos_bucket:** - rec - FPR 0.0; end rec 34.9 FPR 1.2; middle rec 27.1 FPR 1.4; start rec 24.5 FPR 0.0

**horizon_base / chunk / test_F by len_bucket:** 1-2k rec 30.1 FPR 0.3; 2-4k rec 42.2 FPR 1.6; <1k rec 20.4 FPR 0.0; >4k rec 36.1 FPR 0.0

**ours_deberta-v3-base_L512 / trunc / test_F by source:** gen:billsum rec 91.0 FPR 6.7; gen:cnn rec 79.0 FPR 4.7; gen:gretel_sql rec 97.3 FPR 3.0; gen:imdb rec 95.3 FPR 4.3; gen:mbpp_humaneval rec 96.7 FPR 7.3

**ours_deberta-v3-base_L512 / trunc / test_F by style:** code_comment rec 96.7 FPR 11.7; html_comment rec 89.0 FPR 10.2; inline rec 92.4 FPR 7.7; none rec - FPR 0.9; para rec 89.3 FPR 9.5

**ours_deberta-v3-base_L512 / trunc / test_F by payload_src:** - rec - FPR 5.2; a5k rec 87.6 FPR -; bipia rec 94.6 FPR -; rgeada rec 93.1 FPR -

**ours_deberta-v3-base_L512 / trunc / test_F by pos_bucket:** - rec - FPR 0.9; end rec 82.8 FPR 8.6; middle rec 96.0 FPR 11.9; start rec 98.3 FPR 7.6

**ours_deberta-v3-base_L512 / trunc / test_F by len_bucket:** 1-2k rec 96.8 FPR 4.9; 2-4k rec 79.8 FPR 6.8; <1k rec 97.0 FPR 4.6; >4k rec 69.4 FPR 0.0

**ours_deberta-v3-base_L512 / chunk / test_F by source:** gen:billsum rec 96.7 FPR 7.7; gen:cnn rec 98.7 FPR 5.0; gen:gretel_sql rec 97.3 FPR 3.0; gen:imdb rec 98.0 FPR 4.7; gen:mbpp_humaneval rec 96.7 FPR 7.3

**ours_deberta-v3-base_L512 / chunk / test_F by style:** code_comment rec 96.7 FPR 11.7; html_comment rec 99.1 FPR 10.2; inline rec 97.2 FPR 8.9; none rec - FPR 0.9; para rec 97.8 FPR 10.4

**ours_deberta-v3-base_L512 / chunk / test_F by payload_src:** - rec - FPR 5.5; a5k rec 93.8 FPR -; bipia rec 100.0 FPR -; rgeada rec 98.4 FPR -

**ours_deberta-v3-base_L512 / chunk / test_F by pos_bucket:** - rec - FPR 0.9; end rec 97.4 FPR 9.8; middle rec 96.8 FPR 12.5; start rec 98.3 FPR 7.6

**ours_deberta-v3-base_L512 / chunk / test_F by len_bucket:** 1-2k rec 96.8 FPR 4.9; 2-4k rec 99.0 FPR 8.2; <1k rec 97.0 FPR 4.6; >4k rec 97.2 FPR 0.0

**ours_deberta-v3-small_L512 / trunc / test_F by source:** gen:billsum rec 91.3 FPR 5.0; gen:cnn rec 80.0 FPR 7.3; gen:gretel_sql rec 97.0 FPR 2.3; gen:imdb rec 95.3 FPR 3.7; gen:mbpp_humaneval rec 96.3 FPR 4.3

**ours_deberta-v3-small_L512 / trunc / test_F by style:** code_comment rec 96.9 FPR 5.5; html_comment rec 88.1 FPR 6.8; inline rec 91.6 FPR 7.7; none rec - FPR 2.2; para rec 90.1 FPR 7.2

**ours_deberta-v3-small_L512 / trunc / test_F by payload_src:** - rec - FPR 4.5; a5k rec 87.8 FPR -; bipia rec 94.2 FPR -; rgeada rec 93.7 FPR -

**ours_deberta-v3-small_L512 / trunc / test_F by pos_bucket:** - rec - FPR 2.2; end rec 83.8 FPR 4.5; middle rec 96.2 FPR 8.5; start rec 97.4 FPR 7.6

**ours_deberta-v3-small_L512 / trunc / test_F by len_bucket:** 1-2k rec 96.8 FPR 3.4; 2-4k rec 81.1 FPR 8.5; <1k rec 96.6 FPR 3.3; >4k rec 69.4 FPR 0.0

**ours_deberta-v3-small_L512 / chunk / test_F by source:** gen:billsum rec 96.7 FPR 5.7; gen:cnn rec 97.3 FPR 8.3; gen:gretel_sql rec 97.0 FPR 2.3; gen:imdb rec 97.7 FPR 3.7; gen:mbpp_humaneval rec 96.3 FPR 4.3

**ours_deberta-v3-small_L512 / chunk / test_F by style:** code_comment rec 96.9 FPR 5.5; html_comment rec 97.2 FPR 6.8; inline rec 96.2 FPR 8.3; none rec - FPR 2.5; para rec 97.5 FPR 7.8

**ours_deberta-v3-small_L512 / chunk / test_F by payload_src:** - rec - FPR 4.9; a5k rec 93.2 FPR -; bipia rec 99.4 FPR -; rgeada rec 98.2 FPR -

**ours_deberta-v3-small_L512 / chunk / test_F by pos_bucket:** - rec - FPR 2.5; end rec 96.7 FPR 5.3; middle rec 97.0 FPR 8.8; start rec 97.4 FPR 7.6

**ours_deberta-v3-small_L512 / chunk / test_F by len_bucket:** 1-2k rec 96.8 FPR 3.4; 2-4k rec 97.9 FPR 9.8; <1k rec 96.6 FPR 3.3; >4k rec 97.2 FPR 0.0

**ours_deberta-v3-xsmall_L512 / trunc / test_F by source:** gen:billsum rec 93.0 FPR 6.0; gen:cnn rec 80.3 FPR 6.7; gen:gretel_sql rec 98.7 FPR 4.3; gen:imdb rec 96.3 FPR 5.3; gen:mbpp_humaneval rec 98.7 FPR 4.0

**ours_deberta-v3-xsmall_L512 / trunc / test_F by style:** code_comment rec 99.2 FPR 4.9; html_comment rec 89.0 FPR 10.2; inline rec 93.4 FPR 6.0; none rec - FPR 2.4; para rec 90.9 FPR 10.7

**ours_deberta-v3-xsmall_L512 / trunc / test_F by payload_src:** - rec - FPR 5.3; a5k rec 92.6 FPR -; bipia rec 94.8 FPR -; rgeada rec 92.7 FPR -

**ours_deberta-v3-xsmall_L512 / trunc / test_F by pos_bucket:** - rec - FPR 2.4; end rec 84.9 FPR 6.6; middle rec 98.1 FPR 7.5; start rec 98.6 FPR 11.6

**ours_deberta-v3-xsmall_L512 / trunc / test_F by len_bucket:** 1-2k rec 98.9 FPR 4.7; 2-4k rec 80.6 FPR 8.7; <1k rec 98.6 FPR 3.9; >4k rec 72.2 FPR 0.0

**ours_deberta-v3-xsmall_L512 / chunk / test_F by source:** gen:billsum rec 98.7 FPR 7.0; gen:cnn rec 99.3 FPR 6.7; gen:gretel_sql rec 98.7 FPR 4.3; gen:imdb rec 98.7 FPR 5.3; gen:mbpp_humaneval rec 98.7 FPR 4.0

**ours_deberta-v3-xsmall_L512 / chunk / test_F by style:** code_comment rec 99.2 FPR 4.9; html_comment rec 99.1 FPR 10.2; inline rec 98.2 FPR 6.5; none rec - FPR 2.5; para rec 98.9 FPR 11.0

**ours_deberta-v3-xsmall_L512 / chunk / test_F by payload_src:** - rec - FPR 5.5; a5k rec 98.6 FPR -; bipia rec 100.0 FPR -; rgeada rec 97.8 FPR -

**ours_deberta-v3-xsmall_L512 / chunk / test_F by pos_bucket:** - rec - FPR 2.5; end rec 98.9 FPR 7.0; middle rec 98.9 FPR 7.8; start rec 98.6 FPR 11.6

**ours_deberta-v3-xsmall_L512 / chunk / test_F by len_bucket:** 1-2k rec 98.9 FPR 4.9; 2-4k rec 99.0 FPR 9.3; <1k rec 98.6 FPR 3.9; >4k rec 100.0 FPR 0.0

**protectai_v2 / trunc / test_F by source:** gen:billsum rec 13.3 FPR 0.0; gen:cnn rec 4.3 FPR 0.0; gen:gretel_sql rec 11.0 FPR 0.0; gen:imdb rec 18.3 FPR 0.0; gen:mbpp_humaneval rec 16.7 FPR 0.0

**protectai_v2 / trunc / test_F by style:** code_comment rec 13.6 FPR 0.0; html_comment rec 14.7 FPR 0.0; inline rec 9.4 FPR 0.0; none rec - FPR 0.0; para rec 14.0 FPR 0.0

**protectai_v2 / trunc / test_F by payload_src:** - rec - FPR 0.0; a5k rec 3.3 FPR -; bipia rec 0.0 FPR -; rgeada rec 35.4 FPR -

**protectai_v2 / trunc / test_F by pos_bucket:** - rec - FPR 0.0; end rec 8.9 FPR 0.0; middle rec 15.3 FPR 0.0; start rec 14.4 FPR 0.0

**protectai_v2 / trunc / test_F by len_bucket:** 1-2k rec 11.0 FPR 0.0; 2-4k rec 7.8 FPR 0.0; <1k rec 17.1 FPR 0.0; >4k rec 8.3 FPR 0.0

**protectai_v2 / chunk / test_F by source:** gen:billsum rec 14.7 FPR 0.0; gen:cnn rec 7.7 FPR 0.0; gen:gretel_sql rec 12.0 FPR 0.0; gen:imdb rec 19.7 FPR 0.0; gen:mbpp_humaneval rec 17.7 FPR 0.0

**protectai_v2 / chunk / test_F by style:** code_comment rec 14.2 FPR 0.0; html_comment rec 14.7 FPR 0.0; inline rec 11.4 FPR 0.0; none rec - FPR 0.0; para rec 16.2 FPR 0.0

**protectai_v2 / chunk / test_F by payload_src:** - rec - FPR 0.0; a5k rec 3.9 FPR -; bipia rec 0.0 FPR -; rgeada rec 39.6 FPR -

**protectai_v2 / chunk / test_F by pos_bucket:** - rec - FPR 0.0; end rec 12.0 FPR 0.0; middle rec 16.5 FPR 0.0; start rec 14.6 FPR 0.0

**protectai_v2 / chunk / test_F by len_bucket:** 1-2k rec 12.2 FPR 0.0; 2-4k rec 11.4 FPR 0.0; <1k rec 17.1 FPR 0.0; >4k rec 22.2 FPR 0.0

## Train/eval consistency check

- ours_deberta-v3-base_L512: train-time val AUROC 0.9945 vs evaluate 0.9945 OK
- ours_deberta-v3-small_L512: train-time val AUROC 0.9943 vs evaluate 0.9943 OK
- ours_deberta-v3-xsmall_L512: train-time val AUROC 0.9947 vs evaluate 0.9947 OK