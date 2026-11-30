# Reproduction report

- Result: **PASS**
- Commit: `b4c504e928b4d6ee4c27950c17be529ee6a2ed2d` (relevant paths have local changes)
- Python 3.12.4 on Windows-11-10.0.26200-SP0
- Versions: numpy 2.1.3, scipy 1.15.3, scikit-learn 1.5.2, PyYAML 6.0.2, matplotlib 3.10.1

| Stage | Check | Status | Detail |
|---|---|---|---|
| inputs | kit v1.2 zip SHA-256 = inventory kit_sha256 | PASS | 2b29dfd3a369 |
| inputs | 30 test sources present with inventory SHA-256 | PASS |  |
| inputs | 30 committed validation records match inventory SHA-256 | PASS |  |
| import | import_records.py exit 0 | PASS |  |
| import | 60/60 records.jsonl match inventory records_sha256 | PASS |  |
| import | SUP anchor scores | INFO | 90099 rows from 2 anchor_scores.csv |
| tables | tables_prereg: evaluate_final exit 0 | PASS |  |
| tables | tables_prereg/table_A_metrics.csv byte-identical to paper evidence | PASS | 542fe410e095 |
| tables | tables_prereg/table_B_contrasts.csv byte-identical to paper evidence | PASS | f6199f1d57cd |
| tables | tables_prereg/table_C_sensitivity.csv byte-identical to paper evidence | PASS | f7d85a0b5ac6 |
| tables | tables_corrected: evaluate_final exit 0 | PASS |  |
| tables | tables_corrected/table_A_metrics.csv byte-identical to paper evidence | PASS | 35959fcc7726 |
| tables | tables_corrected/table_B_contrasts.csv byte-identical to paper evidence | PASS | 5f96b0428b00 |
| tables | tables_corrected/table_C_sensitivity.csv byte-identical to paper evidence | PASS | f7d85a0b5ac6 |
| step6 | Step 6 canonical rerun exit 0 | PASS |  |
| step6 | devign/complementarity_step6.json identical to tracked 25/11 rerun | PASS | d56c95516bde |
| step6 | devign/joined_validation.csv identical to tracked 25/11 rerun | PASS | cc7023c24f1a |
| step6 | devign/joined_test.csv identical to tracked 25/11 rerun | PASS | ab974623c80a |
| step6 | reveal/complementarity_step6.json identical to tracked 25/11 rerun | PASS | 55612876d349 |
| step6 | reveal/joined_validation.csv identical to tracked 25/11 rerun | PASS | 894f12eeb9a2 |
| step6 | reveal/joined_test.csv identical to tracked 25/11 rerun | PASS | e71379f03d76 |
| step6 | devign Table D | INFO | dMCC -0.0016 [-0.0107; +0.0075] at tau 0.53; repairs 400 vs random p95 464.0 |
| step6 | reveal Table D | INFO | dMCC -0.0078 [-0.0169; -0.0010] at tau 0.2; repairs 164 vs random p95 173.3 |
| pa1 | control (lock 44f00d19) exit 0 | PASS |  |
| pa1 | control contrasts.csv byte-identical to committed ledger | PASS | 5edfb5824f0b |
| pa1 | control sensitivity.csv byte-identical to committed ledger | PASS | d981af7660dc |
| pa1 | canonical Step 6 ledger exit 0 | PASS |  |
| pa1 | sensitivity.csv unchanged by canonical Step 6 | PASS |  |
| pa1 | same contrast rows as committed ledger | PASS | 132 rows |
| pa1 | only P-PRE/P-POST rows and Holm-adjusted p-values change | PASS | 18 expected cell changes |
| pa1 | interval verdicts changed | INFO | none |

| Step | Exit | Seconds |
|---|---:|---:|
| import_records_test | 0 | 5.0 |
| evaluate_final_tables_prereg | 0 | 926.2 |
| evaluate_final_tables_corrected | 0 | 1039.0 |
| step6_canonical | 0 | 874.9 |
| pa1_control | 0 | 63.5 |
| pa1_canonical | 0 | 65.0 |
