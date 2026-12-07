# Do Program Graphs and Retrieved Examples Help an Open-Weight LLM Rank Vulnerable Functions? A Diagnostic Replication of GRACE on Devign and ReVeal

## Abstract

We replicate GRACE, which adds a textual program graph and a retrieved labeled example to a language-model prompt for function-level vulnerability detection. We use one open-weight checkpoint, Qwen3-Coder-30B-A3B-Instruct quantized to Q4_K_M, on the official Devign and ReVeal test sets (2,732 and 2,274 functions), and ask whether the graph and the example help the model rank vulnerable functions higher. Relative to the source-only prompt, the full prompt changed AUROC by −0.0100 (95% CI [−0.0280, 0.0078]) on Devign and −0.0079 ([−0.0357, 0.0183]) on ReVeal; both intervals exclude a gain of 0.02. The MCC conclusion depends on the threshold set: under the registered thresholds the Devign interval still allows a gain of 0.03, while under the retrospective thresholds neither interval does. The model nonetheless responds to the example label. With the example code fixed, flipping only its label changed 20.28% of Devign and 10.69% of ReVeal predictions at the locked B2 thresholds, while repeating the identical prompt changed none of 5,006 predictions. Logistic regression on frozen CodeT5 embeddings exceeded the full prompt by 0.1593 MCC on Devign and 0.1939 on ReVeal under the registered fit (0.1534 and 0.1771 when refitted on the cleaned retrieval bank), although its AUROC reached the registered 0.68 bar only on ReVeal; and at a shared threshold the intervals for adding the prompt’s score to a supervised meta-model excluded a gain of 0.02 MCC. We inspected B0, B1 and B2 test metrics before registering the study and report those comparisons as analyses of existing data. The findings apply to this checkpoint, prompt construction and pair of benchmarks.

**Keywords:** software vulnerability detection, diagnostic replication, in-context learning, program graphs, selective inference

## 1. Introduction

[GRACE](https://doi.org/10.1016/j.jss.2024.112031) classifies functions by giving a language model the source code, a textual representation of the program graph, and similar labeled examples. Lu et al. report gains with GPT-4 on Devign (FFmpeg+Qemu), ReVeal and Big-Vul. We test whether those gains carry over to an open-weight model with a recorded checkpoint and inference configuration. In particular, we ask whether each prompt addition improves the ranking of vulnerable functions or mainly changes how often the model predicts vulnerability.

We start with a source-only prompt, add the target graph, then add a retrieved example. We vary the graph, the example code and its label in separate comparisons. We also compare the resulting detector with supervised classifiers trained on benchmark labels. The paired meta-models test whether the LLM score helps after a query. The routing experiment tests whether the classifier can identify cases worth querying in advance.

The paper makes three contributions. First, it replicates the GRACE prompt on an open-weight checkpoint with a recorded configuration and reports paired cluster-bootstrap intervals on the full Devign and ReVeal test splits. Second, it isolates the example label: a flip intervention keeps the target and example code fixed, and a repeated run of the identical prompt measures how much predictions change without any intervention. Third, it reports ranking quality (AUROC) separately from decisions at a stated cutoff (MCC and positive prediction rate), so that a prompt that makes the model predict vulnerability more often is not mistaken for one that discriminates better. The artifacts keep both the registered and the retrospective thresholds and rebuild every table from the stored scores.

## 2. Background and related work

Graph-based detectors such as [Devign](https://arxiv.org/abs/1909.03496) and [ReVeal](https://arxiv.org/abs/2009.07235) learn from program structure. [GRACE](https://doi.org/10.1016/j.jss.2024.112031) instead gives a language model a textual graph and retrieves examples by similarity. [Kaniewski et al.](https://arxiv.org/abs/2609.37669) studied individual components of retrieval-augmented vulnerability detectors and found that performance depended on the backbone and evaluation setup.

Work on in-context learning has asked whether demonstration labels matter. [Min et al.](https://aclanthology.org/2022.emnlp-main.759/) found that replacing gold labels with random ones barely changed accuracy on many classification tasks, whereas [Wei et al.](https://arxiv.org/abs/2303.03846) found that larger models can follow flipped labels against their prior knowledge. These studies did not cover vulnerability detection, and a flip effect is hard to interpret without knowing how much predictions change when nothing is changed. We flip only the label of the retrieved example, keep its code fixed, and compare the resulting change rate with a repeated run of the identical prompt at the same locked cutoff (Section 4.2). [Ding et al.](https://arxiv.org/abs/2403.18624) document label noise and overlap across benchmark splits. We report results on the official splits and repeat the main comparison after filtering out test functions that overlap with training code.

Vulnerability detectors are often compared by F1 or accuracy at a single cutoff. Such a number mixes how well the scores rank vulnerable functions above others with how often the model predicts vulnerability. On a benchmark where many functions are labeled vulnerable, a prompt that raises the positive prediction rate can raise F1 without improving ranking; on Devign, always predicting vulnerable reaches F1 0.6295. We therefore report AUROC next to MCC and the positive prediction rate at stated cutoffs (Section 4.4). Frozen [CodeT5](https://aclanthology.org/2021.emnlp-main.685/) embeddings and static code metrics give us two ways to build supervised baselines. When the LLM is available as a second predictor, a router must decide whether to query it before seeing its score. We count how often the queried model corrects a baseline error and how often it replaces a correct baseline prediction with an error.

## 3. Replication protocol

### 3.1 Data and splits

We use the official Devign and ReVeal splits and treat vulnerability as the positive class. Validation contains 2,732 Devign and 2,273 ReVeal functions. Test contains 2,732 Devign functions (1,255 labeled vulnerable) and 2,274 ReVeal functions (230 labeled vulnerable).

We build the retrieval banks from training data. We remove exact matches to held-out functions, keep one representative per group of duplicates with consistent labels, and discard groups with conflicting labels. The cleaned banks contain 21,691 Devign and 17,636 ReVeal examples. For the overlap analysis, we exclude exact and near matches to training code from test. We flag near matches at a token 3-gram Jaccard similarity of 0.90 or higher. This leaves 2,472 Devign and 1,978 ReVeal test functions. [Registration and data protocol](https://osf.io/fqgh2/)

### 3.2 Model, prompts and experimental arms

We use Qwen3-Coder-30B-A3B-Instruct with Q4_K_M GGUF quantization and an 8,192-token context. The reference runs use `llama-cpp-python` 0.3.16 with greedy decoding. At the first output position, we take logits `z₀` and `z₁` for the two label tokens and compute `s = exp(z₁) / (exp(z₀) + exp(z₁))`. We record raw response formatting and score validity separately. See §3.5 for runtime exceptions.

The prompt places the target code first, then the graph and example blocks, and ends with a slot for the binary answer. We cap target code at 3,000 tokens and each of the other two blocks at 1,500 tokens. We serialize graph context from a Joern code property graph. B1 takes the first 40 nodes and 80 edges at most. For retrieval, we use CodeT5 representations and rerank candidates by lexical and syntactic similarity. When an example includes a label, it comes from the training bank. The target label stays out of the prompt.

| Arm | Prompt change or control |
|---|---|
| B0 | Target source and task instruction (zero-shot reference). |
| B1 | B0 with serialized graph context. |
| B1-shuf | B1 with the graph of another function matched within ±10% in node count under the same graph budget. Seed 42 is the main paired comparison. |
| B1-full | Graph serialization that fills the graph budget, interpreted with the renderer history in §3.5. |
| B2 | B1 with one retrieved demonstration and its training label. |
| B2-rand | B1 with a randomly selected demonstration and its training label. |
| B2-nolabel | B2 with the demonstration label removed. |
| B2-labelonly | B2 with the demonstration code removed and its label retained. |
| B2-flip | B2 with the demonstration label inverted. |
| B2-rep | Repeat of B2 with the same prompt and an isolated repeat cache tag. |
| B1-H2, B3 family | Evidence-focused graph and contrastive-pair variants, reported as exploratory. |

B1 adds the graph to B0. B2 adds a labeled retrieved example to B1. The controls let us replace the graph, vary the example code or label, or repeat the same prompt to check prediction stability.

```mermaid
flowchart LR
    B0["B0 · Source only"] -->|Add target graph| B1["B1 · Source and graph"]
    B1 -->|Add retrieved example| B2["B2 · Source, graph and example"]
    B1 --> G["Graph replacement and budget controls"]
    B2 --> E["Example selection, label and repeat controls"]
```

*Protocol schematic. The main sequence adds one prompt component at each step.*

### 3.3 Supervised anchors and selective inference

SUP-LR fits logistic regression, with the solver run to convergence (tolerance 10⁻⁸), to 768-dimensional frozen CodeT5 embeddings of the cleaned retrieval bank (Section 3.1) and selects its cutoff on validation. SUP-MLP uses the same embeddings and one hidden layer of width 128. SUP-METRIC fits logistic regression to 26 static code metrics. We report seed 42 in the main tables and retain runs for seeds 43 and 44 in the artifacts. ALL-0 and ALL-1 predict the same class for every function. A Bernoulli expert matched to the LLM’s positive prediction rate serves as a reference for repair counts.

The logistic meta-models share 34 baseline features and three stratified group folds. P_pre uses only features available before querying the LLM. P_post adds the B2 score, an indicator of score validity and interactions with the baseline prediction. Both analyses use the P_pre decision when the LLM score is invalid. In the shared-threshold analysis, we choose the cutoff on P_pre out-of-fold validation scores and apply it to both models. We also compare the models at their separately selected cutoffs.

For routing, we use the supervised H3-B gate as the default classifier. We compare a benefit router trained on validation data, a confidence router, random selection over 20 seeds and an oracle that uses test labels to find cases the LLM can correct. Each router receives the same query budget within a dataset. A repair occurs when the LLM corrects a baseline error. A harm occurs when it replaces a correct baseline prediction with an error.

### 3.4 Metrics and inference

We compute AUROC from continuous scores and summarize the precision–recall curve from the same scores with average precision (AP, reported as AUPRC in the tables). We report MCC, balanced accuracy, F1 and positive prediction rate at specified cutoffs. For comparisons of positive prediction rates, all arms use 0.5. On validation, we select the cutoff with the highest MCC on a grid from 0.01 to 0.99 in steps of 0.01, breaking ties toward 0.5. B2-flip and B2-rep use the B2 cutoff. We evaluate the registered and retrospectively corrected B0/B1 thresholds separately.

We match scores by test ID and compute 95% percentile intervals with 5,000 paired cluster bootstrap draws (seed 20261117), resampling commits on Devign (2,068 test clusters) and source-file hashes on ReVeal (646). The improvement margins are 0.02 AUROC and 0.03 MCC for the prompt comparisons, 0.15 MCC for SUP-LR versus B2, and 0.02 MCC for the meta-model comparison. We use the confidence interval to decide whether a contrast meets its margin. Two-sided McNemar tests compare paired classification errors at the thresholds used for each MCC row. McNemar's p-value tests paired classification errors rather than ΔMCC. The arms may use different cutoffs and have different positive prediction rates. Table B uses PA1 Holm adjustments over 22 tests per B0/B1 threshold policy, including the exploratory B2/B3 and B1/B1-H2 comparisons and the P_pre/P_post comparison at separate validation cutoffs. The last comparison tests post-query predictions. H5.3 evaluates pre-query routing at a fixed budget. The kit adjusts over 18 available tests and therefore can give different adjusted p-values.

### 3.5 Registration, exposure and deviations

Before registration we had inspected test MCC and AUROC for B0, B1 and B2 on both benchmarks, and the raw B2-flip labels for 230 Devign test functions (run I-06). The B2-flip run reported here reran 5 of those 230 and kept 225. The test runs of every other arm, the supervised baselines, the meta-models and the routing analysis took place after registration (B2-rand validation inference had begun before it). We therefore treat contrasts among B0, B1 and B2 as analyses of existing data, mark in Tables A–C which arms were seen, and report each threshold-dependent result under both the registered and the retrospective thresholds. [OSF registration](https://osf.io/fqgh2/) · [Exposure ledger](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

| Item | Consequence for interpretation |
|---|---|
| B0/B1 thresholds | Full-validation recomputation took place after test exposure. We retain the original registered values and label results using the updated values as retrospective. |
| B1-full renderer | After test exposure we corrected the test renderer. The two test versions differ on 4,753 of 5,006 prompts. The corrected renderer reproduced the graph blocks of all 5,005 validation prompts, so the corrected test uses the existing validation cutoffs of 0.99 (Devign) and 0.01 (ReVeal). [Renderer audit](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_bao_cao_metric_cac_arm_hoan_tat.md#L405) |
| B2-rand ReVeal, seeds 42/43 | Each run combines two runtime contracts. Both used SciPy 1.16.3. Seed 44 used one contract across ReVeal test and gave the same conclusion at the AUROC margin. We lack a same-ID, same-prompt comparison across the two contracts. |
| B2-nolabel, B2-labelonly and B2-rep test | Records, model, scores, and process logs match for the six test processes. Evidence for native GPU layer placement and full provenance from those processes is incomplete. [Runtime audit](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/runtime_session_reconciliation_20261110/REPORT.md#L9) |
| Step 6 B2 scores | The first Step 6 analysis used B2 records from before a donor correction that changed the retrieved example for 28 Devign validation and 38 Devign test functions. We reran Step 6 with the corrected B2 scores. Devign estimates changed in the third decimal and no verdict changed; ReVeal was unaffected. Section 4.5 and Appendix C report the rerun. The H5.3 repair check uses the registered 95th percentile; the analysis code had used the 97.5th, and the criterion holds at both. [Change log](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/CHANGES_AFTER_PREREG.md) |
| SUP-LR training set | The first SUP-LR anchor was fitted on the training split before bank cleaning. We refitted it on the cleaned retrieval bank used for retrieval, so the anchor and the prompts draw on the same training data. We also ran the solver to convergence (tolerance 10⁻⁸ instead of the default 10⁻⁴), because the early-stopped solution depends on row order and on the machine. Cutoffs were reselected on validation (Devign 0.36, ReVeal 0.15). The refit took place after test exposure. The SUP-LR − B2 MCC estimate moved from 0.1593 to 0.1534 on Devign and from 0.1939 to 0.1771 on ReVeal. Of the four combinations of training set and tolerance, only the cleaned bank with tolerance 10⁻⁴ puts the Devign estimate below the 0.15 margin (0.1425); the reproduction package reports all four. Tables A and B show the registered fit next to the refit. Step 6 (Section 4.5) still uses the original anchor features. [Change log](https://github.com/kazunguyen/GRACE-summary/tree/docs/phase1-consolidation-20261125/reproduction/donor_sup_tol1e8_20261207) |
| B1-H2 and B3 family | The graph evidence variant and contrastive-pair variants are exploratory in Option 1. The reported B3 configuration used a fixed pair per dataset. |
| Workshop scope | Full mechanism relevance and benchmark label adjudication are deferred. The 30-case A/B review is a descriptive pilot. |

## 4. Results

### 4.1 Replication (RQ1)

The AUROC intervals rule out a gain of 0.02 for B2 over B0 on both benchmarks. The differences were −0.0100 [−0.0280, 0.0078] on Devign and −0.0079 [−0.0357, 0.0183] on ReVeal (95% CIs). Under the registered thresholds, Devign’s MCC interval still allows a gain of 0.03. ReVeal’s interval rules it out. Under the retrospective thresholds, both MCC intervals rule out that gain. Both B0 and B2 test metrics were inspected before registration, so this comparison is an analysis of existing data rather than a prospective test.

**Table A. Selected test metrics, seed 42 for fitted and prompted arms.** MCC is shown under the registered and the retrospective threshold sets, with the cutoff in parentheses. The two sets differ only for B0 and B1; B2 and SUP-LR use their validation locks in both. B0, B1 and B2 test metrics were inspected before registration (Section 3.5). The F1 column uses the common 0.5 rule. ALL-0 always predicts negative, ALL-1 always predicts positive, and RAND(p) predicts positive with probability equal to the test prevalence. Dashes indicate that the export does not report the corresponding metric. *Source:* kit exports `table_A_metrics.csv` in `tables_prereg/` (registered) and `tables_corrected/` (retrospective) at commit bc4b745. SUP-LR is shown for the registered fit (full training split, solver tolerance 10⁻⁴) and for the refit on the cleaned retrieval bank with the solver run to convergence (tolerance 10⁻⁸; Section 3.5). Figure 1 uses the refit. *Refit source:* `reproduction/donor_sup_tol1e8_20261207/anchor/sup_lr_table_a.json`.

| Arm | Devign AUROC | Devign AUPRC | Devign MCC registered (τ) | Devign MCC retrospective (τ) | Devign F1 @ 0.5 | ReVeal AUROC | ReVeal AUPRC | ReVeal MCC registered (τ) | ReVeal MCC retrospective (τ) | ReVeal F1 @ 0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ALL-0 | — | — | — | — | 0.0000 | — | — | — | — | 0.0000 |
| ALL-1 | — | — | — | — | 0.6295 | — | — | — | — | 0.1837 |
| RAND(p) | — | — | — | — | 0.4594 | — | — | — | — | 0.1011 |
| B0 | 0.5405 | 0.5153 | 0.0292 (0.08) | 0.0922 (0.98) | 0.5042 | 0.5740 | 0.1260 | 0.0856 (0.44) | 0.0874 (0.30) | 0.2019 |
| B1 | 0.5335 | 0.5023 | 0.0641 (0.88) | 0.0788 (0.98) | 0.4943 | 0.5841 | 0.1238 | 0.0532 (0.74) | 0.0523 (0.63) | 0.1795 |
| B2 | 0.5305 | 0.4856 | 0.0597 (0.70) | 0.0597 (0.70) | 0.5592 | 0.5662 | 0.1221 | 0.0645 (0.12) | 0.0645 (0.12) | 0.1959 |
| SUP-LR, registered fit | 0.6559 | 0.6321 | 0.2190 (0.37) | 0.2190 (0.37) | 0.5434 | 0.7709 | 0.2841 | 0.2584 (0.15) | 0.2584 (0.15) | 0.2323 |
| SUP-LR, refit | 0.6566 | 0.6335 | 0.2131 (0.36) | 0.2131 (0.36) | 0.5414 | 0.7435 | 0.2657 | 0.2415 (0.15) | 0.2415 (0.15) | 0.2364 |

**Table B. Selected paired test contrasts.** Values are differences in the stated direction with 95% paired cluster bootstrap intervals and the ledger verdict at the specified margin δ. The MCC rows also show raw two-sided McNemar p and PA1 Holm-adjusted p. For comparisons that keep their cutoffs under both policies, we show the Holm value from the retrospective family. AUROC uses continuous scores. No bootstrap draw degenerated for the rows shown. *Direction:* Δ is the first arm minus the second, as written in the Contrast column. *Cutoffs:* “registered” and “retrospective” are the two B0/B1 threshold sets; “locked” is each arm’s validation cutoff, applied unchanged on test; AUROC needs no cutoff. *Holm:* column `mcnemar_p_holm_available_*`, adjusting 22 MCC comparisons (11 per dataset) within each threshold policy. *Source:* [PA1 ledger `contrasts.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/contrasts.csv) at commit bc4b745, rows with partition `full` and seed 42; the ledger stores Δ as `arm_b − arm_a`. *Seen before registration* lists the arms whose test MCC and AUROC we had inspected before the OSF registration. Contrasts between two such arms are analyses of existing data. The retrospective thresholds were selected on validation after this exposure. The SUP-LR rows show the registered fit (source above) and the refit on the cleaned retrieval bank (`reproduction/donor_sup_tol1e8_20261207/pa1_donor_sup_tol1e8/contrasts.csv`).

| Contrast | Metric and policy | Devign Δ [95% CI] and verdict | Devign raw / Holm p | ReVeal Δ [95% CI] and verdict | ReVeal raw / Holm p | Seen before registration |
|---|---|---|---:|---|---:|---|
| B2 − B0 | AUROC | −0.0100 [−0.0280, 0.0078] · Gain ≥ δ excluded | — / — | −0.0079 [−0.0357, 0.0183] · Gain ≥ δ excluded | — / — | Both arms |
| B2 − B0 | MCC, registered | +0.0306 [−0.0080, 0.0681] · Inconclusive | 0.0070 / 0.0633 | −0.0211 [−0.0634, 0.0207] · Gain ≥ δ excluded | < 10⁻⁴ / < 10⁻⁴ | Both arms |
| B2 − B0 | MCC, retrospective | −0.0325 [−0.0750, 0.0106] · Gain ≥ δ excluded | 0.0012 / 0.0132 | −0.0229 [−0.0630, 0.0153] · Gain ≥ δ excluded | < 10⁻⁴ / < 10⁻⁴ | Both arms |
| B2 − B2-rand | AUROC | −0.0013 [−0.0158, 0.0140] · Gain ≥ δ excluded | — / — | −0.0143 [−0.0352, 0.0064] · Gain ≥ δ excluded | — / — | B2 only |
| B2 − B2-rand | MCC, locked | +0.0254 [−0.0152, 0.0673] · Inconclusive | 0.1930 / 0.8045 | +0.0192 [−0.0299, 0.0675] · Inconclusive | < 10⁻⁴ / < 10⁻⁴ | B2 only |
| B2-nolabel − B1 | AUROC | −0.0066 [−0.0183, 0.0052] · Gain ≥ δ excluded | — / — | −0.0120 [−0.0288, 0.0049] · Gain ≥ δ excluded | — / — | B1 only |
| B2-nolabel − B1 | MCC, registered | −0.0123 [−0.0437, 0.0181] · Gain ≥ δ excluded | 0.2836 / 0.6513 | +0.0303 [−0.0132, 0.0733] · Inconclusive | < 10⁻⁴ / < 10⁻⁴ | B1 only |
| B2-nolabel − B1 | MCC, retrospective | −0.0270 [−0.0587, 0.0058] · Gain ≥ δ excluded | 0.0170 / 0.1193 | +0.0312 [−0.0130, 0.0755] · Inconclusive | < 10⁻⁴ / < 10⁻⁴ | B1 only |
| B2-labelonly − B1 | AUROC | +0.0128 [0.0050, 0.0204] · Inconclusive | — / — | +0.0165 [0.0041, 0.0294] · Inconclusive | — / — | B1 only |
| B1 − B0 | AUROC | −0.0070 [−0.0197, 0.0057] · Gain ≥ δ excluded | — / — | +0.0101 [−0.0092, 0.0287] · Inconclusive | — / — | Both arms |
| B1 − B0 | MCC, registered | +0.0349 [−0.0084, 0.0759] · Inconclusive | < 10⁻⁴ / 0.0010 | −0.0324 [−0.0708, 0.0049] · Gain ≥ δ excluded | < 10⁻⁴ / < 10⁻⁴ | Both arms |
| B1 − B0 | MCC, retrospective | −0.0134 [−0.0459, 0.0183] · Gain ≥ δ excluded | 0.4159 / 1.0000 | −0.0351 [−0.0743, 0.0014] · Gain ≥ δ excluded | < 10⁻⁴ / < 10⁻⁴ | Both arms |
| B1 − B1-shuf | AUROC | −0.0096 [−0.0233, 0.0041] · Gain ≥ δ excluded | — / — | +0.0064 [−0.0161, 0.0296] · Inconclusive | — / — | B1 only |
| B1 − B1-shuf | MCC, registered | −0.0207 [−0.0600, 0.0198] · Gain ≥ δ excluded | 0.1303 / 0.6513 | +0.0154 [−0.0220, 0.0547] · Inconclusive | < 10⁻⁴ / < 10⁻⁴ | B1 only |
| B1 − B1-shuf | MCC, retrospective | −0.0060 [−0.0426, 0.0322] · Inconclusive | 0.7263 / 1.0000 | +0.0145 [−0.0250, 0.0559] · Inconclusive | < 10⁻⁴ / < 10⁻⁴ | B1 only |
| SUP-LR − B2 | MCC, locked, registered fit | +0.1593 [0.0952, 0.2267] · Gain meets δ | < 10⁻⁴ / < 10⁻⁴ | +0.1939 [0.1136, 0.2714] · Gain meets δ | < 10⁻⁴ / < 10⁻⁴ | B2 only |
| SUP-LR − B2 | MCC, locked, refit | +0.1534 [0.0891, 0.2206] · Gain meets δ | < 10⁻⁴ / < 10⁻⁴ | +0.1771 [0.1048, 0.2493] · Gain meets δ | < 10⁻⁴ / < 10⁻⁴ | B2 only |

B2 MCC was below 0.15 on both test sets. On Devign, B2 reached an F1 of 0.5592 at the common 0.5 cutoff (Table A) and 0.5485 at the locked B2 cutoff. The always-vulnerable baseline reached 0.6295. Lu et al. report F1 of 0.6511 on FFmpeg+Qemu and 0.4313 on ReVeal in their main comparison. Those figures come from a different model and evaluation sample. Our B2−B0 comparison holds the model and test IDs fixed. [Original study](https://doi.org/10.1016/j.jss.2024.112031)

![Devign ROC curves](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/figures/fig_roc_devign.png?raw=true)
![ReVeal ROC curves](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/figures/fig_roc_reveal.png?raw=true)

*Figure 1. ROC curves for selected prompt arms and the supervised logistic anchor on each official test set. The diagonal marks chance ranking.*

### 4.2 Demonstration effects (RQ2)

At the locked B2 cutoffs, flipping the demonstration label produced net sensitivities of 20.28 percentage points [18.75, 21.76] on Devign and 10.69 [9.15, 12.25] on ReVeal (95% CIs). The flip changed 554 and 243 predictions, respectively. Repeating B2 changed none of the 5,006 predictions. Devign’s interval lies above the specified 15-point threshold, and ReVeal’s lies below it.

**Table C. Demonstration label sensitivity at the locked B2 thresholds.** The CI is for the net percentage-point change, obtained by subtracting the repeat change rate from the flip change rate. *Cutoff:* the B2 validation lock, which B2-flip and B2-rep inherit; a change is a prediction that differs from B2 at that cutoff. *Source:* [PA1 ledger `sensitivity.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/sensitivity.csv) at commit bc4b745, rows with partition `full` and mode `locked_B2`. The kit’s `table_C_sensitivity.csv` uses the common 0.5 cutoff instead and gives different counts. B2 test metrics were inspected before registration. Of the 2,732 Devign B2-flip predictions, 225 come from a pre-registration run whose raw labels we viewed; the remaining Devign and all ReVeal B2-flip and B2-rep predictions were produced after registration.

| Dataset | N | B2 threshold | Flip changes | Repeat changes | Net percentage points [95% CI] |
|---|---:|---:|---:|---:|---:|
| Devign | 2,732 | 0.70 | 554 | 0 | 20.28 [18.75, 21.76] |
| ReVeal | 2,274 | 0.12 | 243 | 0 | 10.69 [9.15, 12.25] |

For B2−B2-rand and B2-nolabel−B1, both datasets had AUROC upper bounds below 0.02 (Table B). On ReVeal, the seed 44 comparison used a single runtime contract and gave B2−B2-rand ΔAUROC of −0.0087 [−0.0304, 0.0142]. B2-labelonly exceeded B1 by 0.0128 [0.0050, 0.0204] AUROC on Devign and 0.0165 [0.0041, 0.0294] on ReVeal. Both point estimates fall below 0.02. Because the B2−B1 intervals contain zero, we apply the Option 1 equivalence rule for B2-labelonly versus B2. The upper bounds on the absolute AUROC difference are 0.0345 on Devign and 0.0588 on ReVeal, above the 0.02 equivalence margin. On ReVeal, B2-labelonly exceeded B2 by 0.0344 AUROC [0.0103, 0.0588]. Two of the three demonstration content criteria were met. Equivalence remains unestablished.

### 4.3 Graph effects (RQ3)

Adding the graph to B0 changed AUROC by −0.0070 [−0.0197, 0.0057] on Devign and +0.0101 [−0.0092, 0.0287] on ReVeal (95% CIs), ruling out a 0.02 gain on Devign only. The B1−B1-shuf contrast led to the same decision on both datasets (Table B). B1-full reached AUROC of 0.5311 on Devign and 0.5782 on ReVeal, compared with 0.5335 and 0.5841 for B1. The B1-full test run uses the corrected renderer, which reproduces the validation prompts behind its cutoffs (Section 3.5). Because the correction was made after test exposure, we report this comparison descriptively and give no interval. Appendix B reports B1-H2 by evidence availability.

### 4.4 Ranking and operating points (RQ4)

Adding a retrieved example raised the positive prediction rate at the shared cutoff of 0.5, while the B2−B1 ΔAUROC intervals contained zero (Devign −0.0030 [−0.0186, 0.0122], ReVeal −0.0179 [−0.0400, 0.0041]). Positive prediction rates rose from 46.63% to 65.08% on Devign and from 27.13% to 46.00% on ReVeal. The highest AUROC among the evaluated LLM arms was 0.6005 for B2-labelonly on ReVeal, below the specified ceiling of 0.62.

![Devign operating points](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/figures/fig_operating_points_devign.png?raw=true)
![ReVeal operating points](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/figures/fig_operating_points_reveal.png?raw=true)

*Figure 2. Positive prediction rate versus MCC at the common 0.5 decision rule for seed-42 prompt arms. Each panel shows one dataset.*

### 4.5 Supervised baselines and incremental value (RQ5)

Under the registered fit, SUP-LR exceeded B2 by 0.1593 MCC [0.0952, 0.2267] on Devign and 0.1939 [0.1136, 0.2714] on ReVeal (95% CIs). After the refit on the cleaned retrieval bank, the differences were 0.1534 [0.0891, 0.2206] and 0.1771 [0.1048, 0.2493] MCC, and 0.1261 [0.0872, 0.1674] and 0.1773 [0.1219, 0.2322] AUROC. All intervals lie well above zero. SUP-LR reached AUROC of 0.6559 (registered fit) and 0.6566 (refit) on Devign, and 0.7709 and 0.7435 on ReVeal; only ReVeal met the separate AUROC criterion of 0.68. The MCC estimates sit close to the 0.15 margin and the intervals are wide, so we do not read the margin itself as decisive: across the four SUP-LR fits in the reproduction package, the Devign estimate ranges from 0.1425 to 0.1593. When we added the B2 score to P_pre’s feature set, the shared-threshold intervals ruled out an MCC gain of 0.02 (Table D).

**Table D. Value of the B2 score after the query.** Both models in each row use the same cutoff selected on P_pre validation predictions.

| Dataset | Shared τ | P_pre MCC | P_post MCC | ΔMCC P_post − P_pre [95% CI] |
|---|---:|---:|---:|---:|
| Devign | 0.53 | 0.2866 | 0.2850 | −0.0016 [−0.0107, 0.0075] |
| ReVeal | 0.20 | 0.3769 | 0.3690 | −0.0078 [−0.0169, −0.0010] |

With separate validation cutoffs, ReVeal’s upper MCC bound rises to 0.0260. At the shared cutoff, its interval lies entirely below zero.

Relative to the H3-B gate on the full test sets, B2 repaired 400 Devign errors and 164 ReVeal errors, while introducing 716 and 875 errors, respectively. The registered 95th percentiles of repairs by the matched random expert were 464.0 and 173.3, so neither repair count exceeded the random reference. Always-negative and always-positive experts on Devign repaired 764 and 257 cases and harmed 998 and 713, respectively. On ReVeal the corresponding repair/harm counts were 201/116 and 114/1,843. The oracle that selects a correct decision when either model is right attained 77.27% and 93.36% accuracy, against gate accuracies of 62.63% and 86.15%.

At a 10% query budget, the benefit router changed balanced accuracy relative to random routing by +0.0195 [0.0129, 0.0262] on Devign and −0.0487 [−0.0748, −0.0249] on ReVeal. Only ReVeal met the H5.3 criteria for ruling out a benefit from routing. Appendix C reports the other budgets.

### 4.6 Retrieval relevance and errors (RQ6)

Both raters selected the retrieved B2 example in all 30 pilot cases (15 per dataset, Cohen’s κ = 1.00 before adjudication). For each case, the packet paired a retrieved B2 example with a random B2-rand example from seed 42. Raters saw the target and both examples under A/B labels. The packet withheld the source arm, benchmark labels and model outcomes. Raters chose an example and scored sink, variable, guard and evidence. The coordinator decoded A/B after receiving both forms.

| Pilot outcome | Devign | ReVeal | Overall |
|---|---:|---:|---:|
| Targets rated by both reviewers | 15 | 15 | 30 |
| Agreement on final A/B choice | 15/15 | 15/15 | 30/30 |
| Retrieved B2 example selected by both | 15/15 | 15/15 | 30/30 |
| Cases requiring adjudication | 0 | 0 | 0 |

The raters selected A in 15 cases and B in 15. They also agreed in all eight rubric columns, which largely tracked the final choice. Their explanations mostly cited shared function families, APIs or modules. We report the pilot descriptively. The unanimous choices leave no separate relevance groups for estimating a difference in accuracy or its confidence interval. Phase 2 covers mechanism-level relevance, conditional accuracy and label adjudication. One form was already in the repository when the second rater completed scoring. The worklog for the later submission states that the rater did not open the earlier form during scoring. Whether a relevant example helps the model detect the vulnerability (H6.1) will be tested in that later phase.

### 4.7 Exploratory extension: prompt-sensitivity meta-learning (LAVE vs. PQVE)

Table D shows that one B2 score adds little to a supervised baseline. A natural follow-up is whether the way Qwen's score changes across prompt variants carries more information. We fitted two L2-penalised logistic meta-models with grouped three-fold validation and an MCC cutoff selected on out-of-fold validation scores. PQVE (Pre-Query Vulnerability Estimator) uses the 34 baseline features of P_pre (Section 3.3), which are available before any LLM query. LAVE (LLM-Augmented Vulnerability Evaluator) adds 10 Qwen score columns from 14 prompt calls per function, three signals derived from the B2 score and its probes, and the 102 products of these signals with baseline features: 149 columns in all. The products are penalised ten times more strongly than the main effects. B1-H2 is not among the inputs. This analysis was not registered.

**Table E. LAVE versus PQVE on the official test sets (exploratory).** Δ is the first model minus the second, with 95% paired cluster bootstrap intervals (5,000 draws, seed 20261117; commits on Devign, source-file hashes on ReVeal). MCC uses the PQVE validation cutoff for both models. LAVE-47 drops the 102 products and keeps the IDs, folds, penalty selection rule and cutoff. *Source:* lave-vulnerability-detection, commit [95ff19a](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/95ff19a32d6a026312e4a6b75637ca7577857d35/evaluating/results/pen10/summary.md) (`evaluating/results/pen10/summary.md`, the run of the 28/11 report) and commit [6cc1362](https://github.com/HuuHieu03/lave-vulnerability-detection/tree/6cc1362e457479e94dc2de6eb140fdfc5f7feb75/LAVE_Ablations/results/pen10) (`LAVE_Ablations/results/pen10/`).

| Comparison | Dataset | ΔAUROC [95% CI] | ΔAP [95% CI] | ΔMCC [95% CI] |
|---|---|---|---|---|
| LAVE − PQVE | Devign | +0.0292 [0.0186, 0.0400] | +0.0294 [0.0149, 0.0439] | +0.0742 [0.0452, 0.1031] |
| LAVE − PQVE | ReVeal | +0.0324 [0.0123, 0.0527] | +0.1457 [0.0976, 0.1949] | +0.0631 [0.0128, 0.1129] |
| LAVE − LAVE-47 | Devign | +0.0158 [0.0085, 0.0232] | +0.0126 [0.0017, 0.0237] | +0.0245 [0.0038, 0.0458] |
| LAVE − LAVE-47 | ReVeal | +0.0201 [0.0053, 0.0361] | +0.0566 [0.0202, 0.0942] | +0.0377 [−0.0000, 0.0750] |
| LAVE-47 − PQVE | Devign | +0.0134 [0.0051, 0.0217] | +0.0168 [0.0072, 0.0265] | +0.0496 [0.0230, 0.0759] |
| LAVE-47 − PQVE | ReVeal | +0.0123 [−0.0061, 0.0294] | +0.0890 [0.0563, 0.1218] | +0.0254 [−0.0153, 0.0649] |

LAVE reached AUROC 0.7446 and MCC 0.3610 on Devign (PQVE 0.7154 and 0.2868), and AUROC 0.8449 and MCC 0.4165 on ReVeal (PQVE 0.8125 and 0.3534). All six LAVE − PQVE intervals lie above zero. The 47-column control splits the gain: the main effects alone improve on PQVE on Devign and in AP on ReVeal, and the interaction products add a further gain in AUROC and AP on both datasets. This result can coexist with Table D because the two analyses use different inputs: Step 6 adds one B2 score, while LAVE uses many prompt variants and their interactions with the baseline features.

We read this result as exploratory for four reasons. First, the test sets had been seen during the development of earlier versions of the extension. Second, LAVE needs 14 Qwen calls for each new function. Third, the gain depends on the configuration: with a uniform penalty on all columns, LAVE − PQVE was +0.0230 [0.0101, 0.0366] and +0.0244 [0.0020, 0.0475] AUROC, +0.0728 [0.0408, 0.1044] and +0.0672 [0.0140, 0.1180] MCC, and the Devign AP interval contained zero (+0.0162 [−0.0016, 0.0341]). Fourth, we have not tested whether the gain holds on independent data. A frozen version of the extension is registered separately for a test on a new dataset and with a second model family, and its results will be reported apart from this paper's registered tables.

## 5. Discussion

B2 predicted vulnerability more often than B1 at the shared cutoff, even though the paired AUROC intervals contained zero. Flipping the example label also changed classifications while leaving the target and example code fixed. Reporting AUROC alongside MCC or F1 makes it possible to distinguish changes in ranking from changes at a particular cutoff.

The raters favored retrieved examples for their code and functional similarity. On the full test sets, the AUROC intervals ruled out the specified gain over random examples. A larger review that labels the underlying defect mechanism could test whether that form of relevance is more informative than code similarity.

SUP-LR gives a reference for judging a model that sees only a prompt. The shared-threshold meta-model tests the harder question of whether an LLM score adds information once a classifier has used its baseline features. The router results suggest that any selective use of B2 would require a policy that can identify likely repairs before querying. The oracle shows the room available under perfect knowledge of those repairs.

## 6. Threats to validity

**Internal validity.** We inspected test data before registration. The retrospective B0/B1 correction changes threshold-dependent results, particularly on Devign. ReVeal’s B2-rand runs for seeds 42 and 43 combine two runtime contracts. Seed 44 repeats the contrast under one runtime contract. We corrected the B1-full test renderer after test exposure. The corrected run matches the validation prompts, but the decision to rerun was made with test results in view, so the graph-budget comparison stays descriptive.

**Construct validity.** Function-level benchmark labels may contain errors or omit context from other functions. Filtering duplicates addresses identifiable training overlap. The common-cutoff positive prediction rate measures how often the model assigns the vulnerable label. The 30-case ratings mostly reflect functional similarity and leave mechanism relevance and label noise for a larger review.

**External and statistical validity.** We evaluated one quantized open-weight checkpoint, two benchmarks and one prompt budget. The original GPT-4 study also used a different evaluation sample. Graph comparisons on ReVeal still allow gains of the specified size. Appendix D reports older API runs as exploratory evidence because outputs could change for identical prompts and some provider responses were empty. The B3, B1-H2 and blind review findings describe the exploratory configurations and samples reported here.

## 7. Conclusion

With quantized Qwen3-Coder-30B-A3B-Instruct on Devign and ReVeal, adding a program graph and a retrieved example to the source-only prompt did not improve ranking by the 0.02 AUROC margin; the paired intervals exclude that gain on both test sets. The same model changed about one in five Devign predictions and one in ten ReVeal predictions when only the example label was flipped, and none when the prompt was repeated. The full prompt thus shifts decisions in response to the example label without a matching gain in discrimination. The Devign MCC conclusion depends on the threshold set. A supervised classifier on frozen embeddings stayed well ahead, and adding the prompt’s score to a supervised meta-model did not reach a 0.02 MCC gain at a shared cutoff. These conclusions cover one checkpoint, one prompt construction and two benchmarks whose B0–B2 test metrics we saw before registration; other models, prompt budgets and datasets need their own tests. The protocol and analysis artifacts are available in the [OSF registration](https://osf.io/fqgh2/) and the [project repository](https://github.com/kazunguyen/GRACE-summary).

## References

1. Lu, G., Ju, X., Chen, X., Pei, W., and Cai, Z. (2024). GRACE: Empowering LLM-based software vulnerability detection with graph structure and in-context learning. *Journal of Systems and Software*, 212, 112031. [DOI](https://doi.org/10.1016/j.jss.2024.112031)
2. Zhou, Y., Liu, S., Siow, J., Du, X., and Liu, Y. (2019). Devign: Effective Vulnerability Identification by Learning Comprehensive Program Semantics via Graph Neural Networks. *NeurIPS*. [Paper](https://arxiv.org/abs/1909.03496)
3. Chakraborty, S., Krishna, R., Ding, Y., and Ray, B. (2022). Deep Learning Based Vulnerability Detection: Are We There Yet? *IEEE Transactions on Software Engineering*. [Paper](https://arxiv.org/abs/2009.07235)
4. Wang, Y., Wang, W., Joty, S., and Hoi, S. C. H. (2021). CodeT5: Identifier-aware Unified Pre-trained Encoder-Decoder Models for Code Understanding and Generation. *EMNLP*. [Paper](https://aclanthology.org/2021.emnlp-main.685/)
5. Min, S., et al. (2022). Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? *EMNLP*. [Paper](https://aclanthology.org/2022.emnlp-main.759/)
6. Ding, Y., et al. (2024). Vulnerability Detection with Code Language Models: How Far Are We? [Preprint](https://arxiv.org/abs/2403.18624)
7. Kaniewski, S., Krämer, T., Bächle, J., Enzweiler, M., Menth, M., and Heer, T. (2026). Retrieve, Reproduce, Reveal: Dissecting Retrieval-Augmented Software Vulnerability Detection. [Preprint](https://arxiv.org/abs/2609.37669)
8. Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., and Ma, T. (2023). Larger language models do in-context learning differently. [Preprint](https://arxiv.org/abs/2303.03846)

## Appendix A. Sensitivity to train overlap

After excluding exact and near matches to training code, B2−B0 ΔAUROC was −0.0204 [−0.0385, −0.0022] on Devign and −0.0242 [−0.0593, 0.0105] on ReVeal. Under the registered thresholds, ΔMCC was +0.0179 [−0.0211, 0.0573] and −0.0273 [−0.0695, 0.0168]. Under the retrospective thresholds, it was −0.0497 [−0.0940, −0.0049] and −0.0339 [−0.0737, 0.0068]. The overlap analysis preserves the conclusion that the AUROC intervals exclude a +0.02 gain, and the registered Devign MCC interval still permits a gain of 0.03.

On the filtered Devign set, both the ΔAUROC interval and the retrospective ΔMCC interval lie below zero, indicating lower B2 performance than B0 on these two metrics.

## Appendix B. Exploratory graph evidence and contrastive demonstrations

For B1-H2 relative to B1, the evidence-present groups gave ΔAUROC of +0.031 [−0.004, 0.065] (934 Devign functions) and +0.061 [−0.008, 0.127] (408 ReVeal functions). The corresponding evidence-missing estimates were +0.002 [−0.014, 0.019] and +0.002 [−0.020, 0.024]. The evidence groups have wide intervals, and the analysis is conditional on evidence availability.

The exploratory B3 configuration used one fixed demonstration pair per dataset. Relative to B2 at 0.5, its positive prediction rate changed by −1.10 and +17.02 percentage points on Devign and ReVeal. Its AUROC differences were +0.0047 [−0.0135, 0.0228] and −0.0369 [−0.0650, −0.0079]. These estimates describe the fixed-pair runs.

## Appendix C. Budget sensitivity

| Dataset | Budget | Queries | Benefit BA | Random BA (mean) | Benefit repairs / harms |
|---|---:|---:|---:|---:|---:|
| Devign | 5% | 137 | 0.6448 | 0.6336 | 34 / 15 |
| Devign | 10% | 274 | 0.6475 | 0.6280 | 54 / 26 |
| Devign | 25% | 683 | 0.6444 | 0.6109 | 127 / 96 |
| ReVeal | 5% | 114 | 0.6643 | 0.6943 | 47 / 24 |
| ReVeal | 10% | 228 | 0.6402 | 0.6888 | 68 / 41 |
| ReVeal | 25% | 569 | 0.6065 | 0.6651 | 85 / 93 |

*The random baseline is the mean over 20 equal-budget draws. Repairs and harms compare the final routed prediction with the H3-B gate before routing.*

## Appendix D. Historical API runs and dev-100

Before the open-weight replication, we explored GRACE variants through commercial APIs. The historical audit reproduced metrics for 36 full-test runs (18 per dataset, 90,108 run–target pairs). The largest absolute difference from a stored metric was below 0.001. The table summarizes those runs and the separately reported DeepSeek and dev-100 results. These analyses predate the current evaluation and serve as exploratory context.

| Historical analysis | Devign | ReVeal |
|---|---|---|
| 36-run API ledger, range across configurations (test MCC) | 0.0510 to 0.1079 | −0.0088 to 0.0706 |
| Qwen3-Coder-480B on Vertex, baseline → full V1+V2 (test MCC) | 0.0691 → 0.0721 | 0.0226 → 0.0505 |
| DeepSeek-V4.1-Flash, full GRACE → H2-guarded (test MCC) | 0.067 → 0.054 | 0.097 → 0.066 |
| Qwen3-Coder-480B, B2 → B3 on dev-100 (MCC) | −0.030 → −0.110 | 0.145 → 0.189 |
| B3 net label sensitivity on dev-100 | 18% | 13% |

On dev-100, the Devign positive prediction rate rose from 29% to 66% in the contrastive comparison. The proposal reports that the ΔMCC interval included zero. It also reports 31% net label sensitivity for B2 and 4% variation in repeated inference. The historical API audit recorded six changed labels under identical prompt hashes in two Vertex calls and 9,206 empty provider responses. [All 36 runs](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/evidence/historical_api_36.csv) · [Historical results in §2.1 and §2.3 of the proposal](https://github.com/kazunguyen/GRACE-summary/blob/main/docs/20261111/Option1-De_cuong_nghien_cuu_GRACE_hop_nhat.docx)

## Draft source map

- [Option 1 unified proposal](https://github.com/kazunguyen/GRACE-summary/blob/main/docs/20261111/Option1-De_cuong_nghien_cuu_GRACE_hop_nhat.docx), [shortened roadmap](https://github.com/kazunguyen/GRACE-summary/blob/main/docs/20261111/Option1-Danh_gia_tien_do_va_lo_trinh_GRACE_2026-11-11.docx) and [registration text in the repository](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md).
- Tables A–C. [Registered kit CSVs](https://github.com/kazunguyen/GRACE-summary/tree/main/%5BOfficial%5D-Paper/evidence/tables_prereg), [retrospective kit CSVs](https://github.com/kazunguyen/GRACE-summary/tree/main/%5BOfficial%5D-Paper/evidence/tables_corrected), [full PA1 contrasts](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/analysis_pa1_20261111/full_tables/contrasts.csv) and [12 November metric report](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_bao_cao_metric_cac_arm_hoan_tat.md). H3.1c in the kit CSVs is the exploratory B1-H2 contrast.
- Paper Table C uses the full and locked_B2 rows from the [PA1 label sensitivity ledger](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/analysis_pa1_20261111/full_tables/sensitivity.csv). Kit Table C uses the common 0.5 cutoff.
- Table D, repair/harm, routing and Appendix C use Step 6 with the canonical B2 scores (after the 66-row donor rerun). [Shared-threshold analysis](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/evidence/h52_shared_threshold.json), [Step 6 rerun at commit bc4b745](https://github.com/kazunguyen/GRACE-summary/tree/bc4b745/STEP6_supervised_anchors/runs/complementarity_step6/step6_lock_64fb2c99d904_rerun_canonical_b2_20261125) and the [change log entry of 25 November](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/CHANGES_AFTER_PREREG.md). Table D: P_post − P_pre at the P_pre validation cutoff. Repair/harm: B2 at 0.5 against the H3-B gate. Routing: benefit router minus the mean of 20 random routers.
- [Reproduction package](https://github.com/kazunguyen/GRACE-summary/tree/bc4b745/reproduction) rebuilds Tables A–D and the PA1 ledger from the stored scores and checks them against these files.
- RQ6. [30-case review worklog and decoded A/B summary](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_step8_cham_mu_30_ca.md).
- [Readback after validation completion](https://github.com/kazunguyen/GRACE-summary/blob/main/worklogs/2026-11-13_pa1_bo_sung_validation_va_doi_chieu_bang.md) and [independent audit](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-13_pa1_doi_soat_doc_lap_le_anh_duy.md). The audit distinguishes the confidence intervals Duy recomputed from those checked against existing outputs.
