# Sensitivity tables (built from stored results)

## S1. SUP-LR - B2 (H5.1) by training set and solver tolerance

Delta = M(SUP-LR) - M(B2); SUP-LR at its validation MCC threshold, B2 at its locked threshold; paired cluster bootstrap, 5,000 draws, seed 20261117. Verdict: benefit if CI low > 0 and dMCC >= 0.15.

| Dataset | Train set | n | tol | tau | AUROC(SUP-LR) | dAUROC [95% CI] | dMCC [95% CI] | dMCC verdict | AUROC >= 0.68 |
|---|---|---|---|---|---|---|---|---|---|
| devign | full | 21854 | 0.0001 | 0.37 | 0.6559 | +0.1254 [+0.0862; +0.1672] | +0.1593 [+0.0952; +0.2267] | benefit | no |
| devign | full | 21854 | 1e-08 | 0.37 | 0.6560 | +0.1256 [+0.0865; +0.1674] | +0.1527 [+0.0889; +0.2200] | benefit | no |
| devign | donor | 21691 | 0.0001 | 0.35 | 0.6563 | +0.1258 [+0.0867; +0.1672] | +0.1425 [+0.0787; +0.2102] | inconclusive | no |
| devign | donor | 21691 | 1e-08 | 0.36 | 0.6566 | +0.1261 [+0.0872; +0.1674] | +0.1534 [+0.0891; +0.2206] | benefit | no |
| reveal | full | 18187 | 0.0001 | 0.15 | 0.7709 | +0.2048 [+0.1426; +0.2636] | +0.1939 [+0.1136; +0.2714] | benefit | yes |
| reveal | full | 18187 | 1e-08 | 0.15 | 0.7706 | +0.2044 [+0.1421; +0.2634] | +0.1961 [+0.1152; +0.2735] | benefit | yes |
| reveal | donor | 17636 | 0.0001 | 0.10 | 0.7433 | +0.1771 [+0.1220; +0.2317] | +0.1752 [+0.1077; +0.2414] | benefit | yes |
| reveal | donor | 17636 | 1e-08 | 0.15 | 0.7435 | +0.1773 [+0.1219; +0.2322] | +0.1771 [+0.1048; +0.2493] | benefit | yes |

## S2. Step 6: registered pipeline vs. the rewritten thesis pipeline

Registered: canonical-B2 rerun of lock step6_lock_64fb2c99d904 (this repository). Rewritten: Complementarity/ of final-v4 (Graduation-Project commit cff656de88ca7622030d79048988dc08d1081d7c), SUP fit on the donor bank. The rewritten pipeline was built after the test sets had been seen.

| Dataset | Item | Registered pipeline | Rewritten (thesis) |
|---|---|---|---|
| devign | H5.2 dMCC (B2 scores added - not added), shared threshold | -0.0016 [-0.0107; +0.0075] | +0.0135 [+0.0013; +0.0255] |
| devign | H5.2 dMCC, each model at its own threshold | -0.0039 [-0.0149; +0.0073] | +0.0025 [-0.0110; +0.0168] |
| devign | B2 repairs / harms of the base classifier | 400 / 716 (gate at train-OOF threshold, B2 at 0.5) | 453 / 810 (gate at validation threshold, B2 at its locked threshold) |
| devign | H5.3 dBA(benefit - random), budget 10% | +0.0195 [+0.0129; +0.0262] | +0.0187 [+0.0102; +0.0270] |
| devign | H5.3 criteria met | 2/4 | 2/4 |
| reveal | H5.2 dMCC (B2 scores added - not added), shared threshold | -0.0078 [-0.0169; -0.0010] | +0.0013 [-0.0105; +0.0112] |
| reveal | H5.2 dMCC, each model at its own threshold | -0.0011 [-0.0290; +0.0260] | +0.0003 [-0.0164; +0.0151] |
| reveal | B2 repairs / harms of the base classifier | 164 / 875 (gate at train-OOF threshold, B2 at 0.5) | 121 / 1011 (gate at validation threshold, B2 at its locked threshold) |
| reveal | H5.3 dBA(benefit - random), budget 10% | -0.0487 [-0.0748; -0.0249] | -0.0292 [-0.0522; -0.0085] |
| reveal | H5.3 criteria met | 4/4 | 4/4 |
