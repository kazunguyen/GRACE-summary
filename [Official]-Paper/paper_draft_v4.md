# Prompt Sensitivity and Predictive Value in LLM-Based Vulnerability Detection: A Preregistered Diagnostic Replication of GRACE, with Tests on PrimeVul and a Second Model Family

## Abstract

When a language model's vulnerability predictions change because the prompt gains a program graph or a labeled example, do the changes come with better ranking or better classification? We study this question on GRACE, which adds a textual program graph and a retrieved labeled example to the prompt, and on LAVE, a meta-model that combines several prompt scores with supervised features. With one open-weight checkpoint, Qwen3-Coder-30B-A3B-Instruct quantized to Q4_K_M, on the official Devign and ReVeal test sets (2,732 and 2,274 functions), the full GRACE prompt changed AUROC relative to the source-only prompt by −0.0100 (95% CI [−0.0280, 0.0078]) on Devign and −0.0079 ([−0.0357, 0.0183]) on ReVeal; both intervals exclude a gain of 0.02. The MCC conclusion depends on the threshold set. The model nonetheless responded to the example label: with the example code fixed, flipping only its label changed 20.28% of Devign and 10.69% of ReVeal predictions at the locked thresholds, while repeating the identical prompt changed none of 5,006 predictions. Most of these changes went against the new label. Logistic regression on frozen CodeT5 embeddings exceeded the full prompt by 0.1593 MCC on Devign and 0.1939 on ReVeal, and adding the prompt score to a supervised meta-model did not reach a 0.02 MCC gain at a shared threshold. We had inspected B0, B1 and B2 test metrics before preregistration and report those comparisons as analyses of existing data. A second preregistered study then applied an eight-call LAVE, locked on validation data, once to 1,106 paired PrimeVul test functions never used in development. Its MCC differed from a 34-feature supervised model by −0.0047 (95% CI [−0.0478, 0.0376]), which the registered rule classifies as inconclusive; both models ranked functions only slightly better than chance, and LAVE separated vulnerable functions from their patches less often than the supervised model. With Gemma-4-26B-A4B-it on the same Devign and ReVeal functions, the full prompt ranked vulnerable functions better than the source-only prompt (ΔAUROC +0.0226 [0.0101, 0.0349] and +0.0487 [0.0245, 0.0728]); flipping the example label changed 9.22% and 12.53% of predictions, mostly toward the new label; and LAVE again showed no clear MCC difference. None of the six registered Gemma contrasts met its decision rule after Holm adjustment. Prompt-induced prediction changes were therefore common, but they came with better ranking only for one model configuration and did not translate into a gain over supervised features. The findings apply to these checkpoints, prompt constructions and benchmarks.

**Keywords:** software vulnerability detection, diagnostic replication, preregistration, in-context learning, program graphs, PrimeVul, prompt sensitivity

## 1. Introduction

[GRACE](https://doi.org/10.1016/j.jss.2024.112031) classifies functions by giving a language model the source code, a textual representation of the program graph, and similar labeled examples. Lu et al. report gains with GPT-4 on Devign (FFmpeg+Qemu), ReVeal and Big-Vul. We test whether those gains carry over to an open-weight model with a recorded checkpoint and inference configuration. In particular, we ask whether each prompt addition improves the ranking of vulnerable functions or mainly changes how often the model predicts vulnerability.

We start with a source-only prompt, add the target graph, then add a retrieved example. We vary the graph, the example code and its label in separate comparisons. We also compare the resulting detector with supervised classifiers trained on benchmark labels. The paired meta-models test whether the LLM score helps after a query. The routing experiment tests whether the classifier can identify cases worth querying in advance.

The paper makes four contributions. First, it replicates the GRACE prompt on an open-weight checkpoint with a recorded configuration and reports paired cluster-bootstrap intervals on the full Devign and ReVeal test splits. Second, it isolates the example label: a flip intervention keeps the target and example code fixed, and a repeated run of the identical prompt measures how much predictions change without any intervention. Third, it reports ranking quality (AUROC) separately from decisions at a stated cutoff (MCC and positive prediction rate), so that a prompt that makes the model predict vulnerability more often is not mistaken for one that discriminates better. The artifacts keep both the registered and the retrospective thresholds and rebuild the diagnostic comparison tables from stored scores. Fourth, a second registered study (Sections 3.6, 4.8 and 4.9) tests the exploratory meta-model of Section 4.7 on PrimeVul, a dataset not used during its development, and repeats the main diagnostics with a model from another family. Its thresholds and model weights were committed before any test prompt was scored.

The common question behind these parts is when a context-induced change in predictions comes with better ranking or classification. A prompt component can change many predictions without changing AUROC, for example by moving scores across the cutoff in both directions. We therefore report, for each component, how many predictions it changes, in which direction, and what happens to ranking and to MCC at a locked cutoff.

**Status of each result.** We label every result as one of three kinds. *Primary* results are the contrasts with a registered decision rule: Table B in the first study (with the exposure caveats of Section 3.5) and the registered E1 and E2 contrasts (Sections 4.8 and 4.9). *Secondary* results were named in a registration as descriptive or sensitivity analyses. *Exploratory* results were added after the corresponding test results were known; Sections 4.7 and 4.10 and Appendices B, D and E are exploratory. For each result we also state which of its test data we had seen before.

## 2. Background and related work

Graph-based detectors such as [Devign](https://arxiv.org/abs/1909.03496) and [ReVeal](https://arxiv.org/abs/2009.07235) learn from program structure. [GRACE](https://doi.org/10.1016/j.jss.2024.112031) instead gives a language model a textual graph and retrieves examples by similarity. GRACE has already been re-evaluated with open-weight models. [Kaniewski et al.](https://arxiv.org/abs/2609.37669) reproduced several retrieval-augmented detectors and, in one of their research questions, ran GRACE on 5,480 PrimeVul pairs with open-weight backbones. They scored the pairs by pairwise accuracy and F1; the best GRACE configuration reached a pairwise accuracy of 0.17, and their component ablations covered other detectors. Our study differs in what it varies and how it measures. We change one prompt component at a time on the original Devign and ReVeal splits, flip or remove only the example label, repeat identical prompts to measure run-to-run change, compare with supervised baselines on the same functions, and report AUROC and pair-rank, which do not depend on a cutoff, next to MCC at locked cutoffs. Our PrimeVul test is smaller (553 pairs after removing overlap with Devign, ReVeal and earlier evaluation pairs) and evaluates a meta-model rather than GRACE itself.

Three recent studies bear on our measurements. [Stoltman et al.](https://arxiv.org/abs/2606.25356) compared program representations in LLM prompts on a PrimeVul-derived sample of 107 cases and found that graph-only prompts outperformed source-plus-graph prompts, which they attribute to context dilution. Their study uses graph-only prompts and accuracy on valid answers, whereas we add the graph to the source, as GRACE does, and measure AUROC over all scores; the two designs answer different questions. In our setting the graph brought no consistent ranking gain with either model. [Cichoń and Dmitruk](https://arxiv.org/abs/2609.32890) showed on paired benchmarks that function-level scores track how often a model flags code more than they track pair-level correctness, and that both functions of a pair receive the same answer more often than independence predicts. This is why we report the positive prediction rate and the four pair states (both correct, both wrong, both flagged, both cleared) next to MCC. [Bian et al.](https://arxiv.org/abs/2611.24489) reported that detectors on PrimeVul often score a fix above its vulnerable version and traced this mainly to function length; we therefore report pair-rank separately by the length difference within each pair (Section 4.10).

Work on in-context learning has asked whether demonstration labels matter. [Min et al.](https://aclanthology.org/2022.emnlp-main.759/) found that replacing gold labels with random ones barely changed accuracy on many classification tasks, whereas [Wei et al.](https://arxiv.org/abs/2303.03846) found that larger models can follow flipped labels against their prior knowledge. These studies did not cover vulnerability detection, and a flip effect is hard to interpret without knowing how much predictions change when nothing is changed. We flip only the label of the retrieved example, keep its code fixed, and compare the resulting change rate with a repeated run of the identical prompt at the same locked cutoff (Section 4.2). [Ding et al.](https://arxiv.org/abs/2403.18624) document label noise and overlap across benchmark splits. We report results on the official splits and repeat the main comparison after filtering out test functions that overlap with training code.

Vulnerability detectors are often compared by F1 or accuracy at a single cutoff. Such a number mixes how well the scores rank vulnerable functions above others with how often the model predicts vulnerability. On a benchmark where many functions are labeled vulnerable, a prompt that raises the positive prediction rate can raise F1 without improving ranking; on Devign, always predicting vulnerable reaches F1 0.6295. We therefore report AUROC next to MCC and the positive prediction rate at stated cutoffs (Section 4.4). Frozen [CodeT5](https://aclanthology.org/2021.emnlp-main.685/) embeddings and static code metrics give us two ways to build supervised baselines. When the LLM is available as a second predictor, a router must decide whether to query it before seeing its score. We count how often the queried model corrects a baseline error and how often it replaces a correct baseline prediction with an error.

## 3. Replication protocol

### 3.1 Data and splits

We use the official Devign and ReVeal splits and treat vulnerability as the positive class. Validation contains 2,732 Devign and 2,273 ReVeal functions. Test contains 2,732 Devign functions (1,255 labeled vulnerable) and 2,274 ReVeal functions (230 labeled vulnerable).

We build the retrieval banks from training data. We remove exact matches to held-out functions, keep one representative per group of duplicates with consistent labels, and discard groups with conflicting labels. The cleaned banks contain 21,691 Devign and 17,636 ReVeal examples. For the overlap analysis, we exclude exact and near matches to training code from test. We flag near matches at a token 3-gram Jaccard similarity of 0.90 or higher. This leaves 2,472 Devign and 1,978 ReVeal test functions. [Registration and data protocol](https://osf.io/hpwyc/)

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

![Prompt arms and controls](figures/protocol_en.png)

*Protocol schematic. The main sequence adds one prompt component at each step.*

### 3.3 Supervised anchors and selective inference

The registered SUP-LR specification fits logistic regression to 768-dimensional frozen CodeT5 embeddings from the full training split, at a solver tolerance of 10⁻⁴. A sensitivity analysis refits SUP-LR on the cleaned retrieval bank with tolerance 10⁻⁸. Each fit selects its cutoff on validation. SUP-MLP uses the same embeddings and one hidden layer of width 128. SUP-METRIC fits logistic regression to 26 static code metrics. We report seed 42 in the main tables and retain runs for seeds 43 and 44 in the artifacts. ALL-0 and ALL-1 predict the same class for every function. A Bernoulli expert matched to the LLM’s positive prediction rate serves as a reference for repair counts.

The logistic meta-models share 34 baseline features and three stratified group folds. P_pre uses only features available before querying the LLM. P_post adds the B2 score, an indicator of score validity and interactions with the baseline prediction. Both analyses use the P_pre decision when the LLM score is invalid. In the shared-threshold analysis, we choose the cutoff on P_pre out-of-fold validation scores and apply it to both models. We also compare the models at their separately selected cutoffs.

For routing, a supervised classifier on the baseline features serves as the default decision (the gate). We compare a benefit router trained on validation data, a confidence router, random selection over 20 seeds and an oracle that uses test labels to find cases the LLM can correct. Each router receives the same query budget within a dataset. A repair occurs when the LLM corrects a baseline error. A harm occurs when it replaces a correct baseline prediction with an error.

### 3.4 Metrics and inference

We compute AUROC from continuous scores and summarize the precision–recall curve from the same scores with average precision (AP, reported as AUPRC in the tables). We report MCC, balanced accuracy, F1 and positive prediction rate at specified cutoffs. For comparisons of positive prediction rates, all arms use 0.5. On validation, we select the cutoff with the highest MCC on a grid from 0.01 to 0.99 in steps of 0.01, breaking ties toward 0.5. B2-flip and B2-rep use the B2 cutoff. We evaluate the registered and retrospectively corrected B0/B1 thresholds separately.

We match scores by test ID and compute 95% percentile intervals with 5,000 paired cluster bootstrap draws (seed 20261117), resampling commits on Devign (2,068 test clusters) and source-file hashes on ReVeal (646). The improvement margins are 0.02 AUROC and 0.03 MCC for the prompt comparisons, 0.15 MCC for SUP-LR versus B2, and 0.02 MCC for the meta-model comparison. We use the confidence interval to decide whether a contrast meets its margin. Two-sided McNemar tests compare paired classification errors at the thresholds used for each MCC row. McNemar's p-value tests paired classification errors rather than ΔMCC. The arms may use different cutoffs and have different positive prediction rates. Table B uses the analysis ledger's Holm adjustments over 22 tests per B0/B1 threshold policy, including the exploratory B2/B3 and B1/B1-H2 comparisons and the P_pre/P_post comparison at separate validation cutoffs. The last comparison tests post-query predictions. H5.3 evaluates pre-query routing at a fixed budget. The kit adjusts over 18 available tests and therefore can give different adjusted p-values.

### 3.5 Registration, exposure and deviations

Before registration we had inspected test MCC and AUROC for B0, B1 and B2 on both benchmarks, and the raw B2-flip labels for 230 Devign test functions. The B2-flip run reported here reran 5 of those 230 and kept 225. The test runs of every other arm, the supervised baselines, the meta-models and the routing analysis took place after registration (B2-rand validation inference had begun before it). We therefore treat contrasts among B0, B1 and B2 as analyses of existing data, mark in Tables A–C which arms were seen, and report each threshold-dependent result under both the registered and the retrospective thresholds. [OSF registration](https://osf.io/hpwyc/) · [Exposure ledger](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

| Item | Consequence for interpretation |
|---|---|
| B0/B1 thresholds | Full-validation recomputation took place after test exposure. We retain the original registered values and label results using the updated values as retrospective. |
| B1-full renderer | After test exposure we corrected the test renderer. The two test versions differ on 4,753 of 5,006 prompts. The corrected renderer reproduced the graph blocks of all 5,005 validation prompts, so the corrected test uses the existing validation cutoffs of 0.99 (Devign) and 0.01 (ReVeal). [Renderer audit](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_bao_cao_metric_cac_arm_hoan_tat.md#L405) |
| B2-rand ReVeal, seeds 42/43 | Each run combines two runtime contracts. Both used SciPy 1.16.3. Seed 44 used one contract across ReVeal test and gave the same conclusion at the AUROC margin. We lack a same-ID, same-prompt comparison across the two contracts. |
| B2-nolabel, B2-labelonly and B2-rep test | Records, model, scores, and process logs match for the six test processes. Evidence for native GPU layer placement and full provenance from those processes is incomplete. [Runtime audit](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/runtime_session_reconciliation_20261110/REPORT.md#L9) |
| B2 scores in the meta-model analysis | The first meta-model and routing analysis used B2 records from before a donor correction that changed the retrieved example for 28 Devign validation and 38 Devign test functions. We reran that analysis with the corrected B2 scores. Devign estimates changed in the third decimal and no verdict changed; ReVeal was unaffected. Section 4.5 and Appendix C report the rerun. The H5.3 repair check uses the registered 95th percentile; the analysis code had used the 97.5th, and the criterion holds at both. [Change log](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/CHANGES_AFTER_PREREG.md) |
| SUP-LR training set | The first SUP-LR anchor was fitted on the training split before bank cleaning. We refitted it on the cleaned retrieval bank used for retrieval, so the anchor and the prompts draw on the same training data. We also ran the solver to convergence (tolerance 10⁻⁸ instead of the default 10⁻⁴), because the early-stopped solution depends on row order and on the machine. Cutoffs were reselected on validation (Devign 0.36, ReVeal 0.15). The refit took place after test exposure. The SUP-LR − B2 MCC estimate moved from 0.1593 to 0.1534 on Devign and from 0.1939 to 0.1771 on ReVeal. Of the four combinations of training set and tolerance, only the cleaned bank with tolerance 10⁻⁴ puts the Devign estimate below the 0.15 margin (0.1425); the reproduction package reports all four. Tables A and B show the registered fit next to the refit. The meta-model and routing analysis (Section 4.5) still uses the original anchor features. [Change log](https://github.com/kazunguyen/GRACE-summary/tree/docs/phase1-consolidation-20261125/reproduction/donor_sup_tol1e8_20261207) |
| B1-H2 and B3 family | The graph evidence variant and contrastive-pair variants are exploratory. The reported B3 configuration used a fixed pair per dataset. |
| Scope of the pilot review | Full mechanism relevance and benchmark label adjudication are deferred. The 30-case A/B review is a descriptive pilot. |

### 3.6 Registered extension: PrimeVul and a second model family

After the analyses above, we registered a second study before running it ([OSF 5fb7r](https://osf.io/5fb7r), DOI 10.17605/OSF.IO/5FB7R, public on 10 December 2026, 11:30 UTC). It links to the earlier registration and has two parts.

**E1 (PrimeVul, Qwen).** E1 asks whether the meta-model explored in Section 4.7 adds information on data that played no role in its development. We use the paired functions of [PrimeVul](https://arxiv.org/abs/2403.18624): each pair holds a vulnerable function and its patched version. We removed pairs whose two functions are identical after token normalization, pairs in which either function overlaps Devign or ReVeal (exact match or token 3-gram Jaccard ≥ 0.90), and pairs that duplicate an earlier evaluation pair. The test split then has 1,106 functions in 553 pairs from 541 commits; validation has 1,102 functions in 551 pairs from 534 commits. Labels are balanced by design. The supervised components and the retrieval bank use a cleaned PrimeVul training split of 8,627 functions. Qwen scores eight prompts per function (B0, B1, B1-full, B2, B2-flip, B2-labelonly, B2-nolabel and B2-rand with seed 42) on the original runtime. PQVE34 uses the 34 features available before querying the LLM. LAVE45 adds the eight scores and three B2-derived signals, and LAVE147 adds 102 interactions between those signals and the baseline features. For each model we select the L2 penalty by grouped three-fold out-of-fold average precision on validation and then the MCC cutoff on the out-of-fold scores. The frozen code is tag `ext20-freeze-v1`. Model weights and cutoffs were committed before the test prompts were built.

The primary quantity is ΔMCC = MCC(LAVE147) − MCC(PQVE34) at each model's own cutoff, with a 95% paired cluster-bootstrap interval [L, U] over commits (5,000 draws, seed 20261117). With point estimate d, the registered decision order is: U < 0, harm; otherwise U < 0.02, a gain of 0.02 is ruled out; otherwise L > 0 and d ≥ 0.02, benefit; otherwise inconclusive. AUROC, average precision, the share of pairs in which both functions are classified correctly (pair-correct), the share of pairs in which the vulnerable function scores above its patch (pair-rank), the contrasts 147 − 45 and 45 − 34, and two subsets are descriptive. The subsets keep pairs whose two functions both have a code property graph (524 pairs) and pairs with no function flagged as a near duplicate of training code (515 pairs). Joern produced no usable graph for 56 of the 1,106 test functions: 48 runs ended with an error that Joern itself reports, and 8 graphs were rejected by the quality filter. The registered coverage criterion counts only the second kind (8 of 1,058, 0.76%). We fixed this counting rule in the OSF update of 10 December 2026, after the raw missing rate was known and before any test score existed. All 56 prompts use the renderer's missing-graph path, and the complete-graph subset (Appendix F) shows the effect of excluding them. Joern numbers graph nodes per processing batch, so the same function could receive different node IDs depending on its batch position. A training-data check before any PrimeVul model call showed that this changed up to 40 of 40 prompts; with node IDs renumbered within each function, none changed. All PrimeVul prompts therefore use local node numbering.

**E2 (Devign and ReVeal, Gemma).** E2 repeats three diagnostics with [Gemma-4-26B-A4B-it](https://huggingface.co/google/gemma-4-26B-A4B-it) (Q4_K_M GGUF, native llama.cpp scorer, digits 0 and 1 as single tokens, thinking disabled) on the same Devign and ReVeal test functions and the same retrieved examples: (a) B2 against B0, with margins of 0.02 AUROC and 0.03 MCC; (b) net label sensitivity d, the flip change rate minus the repeat change rate at the locked B2 cutoff, against 0.15; and (c) LAVE147 against PQVE34, refitted on Gemma validation scores. B0 and B2 cutoffs come from Gemma validation, and B2-flip and B2-rep inherit the B2 cutoff. Each comparison has a one-sided test with a null-centred cluster-bootstrap p-value (commits on Devign, source files on ReVeal), and Holm's method adjusts the six p-values. By design, E1 used 17,664 model calls (eight prompts for each of the 1,102 validation and 1,106 test functions) and E2 85,094 (nine arms on 5,006 test functions and eight arms on 5,005 validation functions). These counts exclude the technical checks before each run and the outputs of discarded sessions (below). Gemma's prompts are identical to Qwen's in every arm, but Gemma runs with an additional system instruction on a newer native runtime. A pre-run check that replayed 600 Qwen prompts on that runtime gave a Spearman correlation of 0.976 with the original scores and 95.3% agreement at the registered cutoffs, below the planned 0.99 and 98%. E1 therefore kept the original Qwen runtime, and we interpret Gemma–Qwen differences only as differences between two configurations (model, system instruction and runtime together). Before registration we had seen metrics from August 2026 Gemma-4 runs on the same Devign and ReVeal test functions, made through a hosted API with the original GRACE prompts. E2 is therefore a replication under a new runtime and a fixed protocol rather than a test on unseen data.

**Validation lock of E1.** The grouped out-of-fold search selected C = 0.001 for all three models, the smallest value of the grid. The out-of-fold AP was 0.5715 for PQVE34, 0.5653 for LAVE45 and 0.5506 for LAVE147, and this order held at every C on the grid. Because every selected value sits at the grid edge, a stronger penalty might have been chosen on a wider grid; we report the locked fit and treat this as a limitation.

**Table T. Timeline of the registered extension (UTC).** Each step links to a commit, a run log or an OSF update in the LAVE repository and on OSF 5fb7r.

| Part | Step | Time | Evidence |
|---|---|---|---|
| Both | Registration public | 10 Dec 2026, 11:30 | OSF 5fb7r |
| E1 | Model weights and cutoffs committed | 11 Dec, 02:22 | commit `db3fa13` |
| E1 | Test scoring started | 11 Dec, 02:41 | run log |
| E1 | Runtime-check change filed | 11 Dec, 03:23 | OSF update |
| E1 | Test labels joined | 11 Dec, 18:53 | analysis log |
| E1 | Score hashes and result table committed together | 11 Dec, 18:54 | commit `05fc14f` |
| E2 | Gemma cutoffs and E2a/E2b lock committed | 12 Dec, 04:58 | lock commit |
| E2 | Test scoring started | 12 Dec, 04:59 | run log |
| E2 | Runtime-check change filed | 12 Dec, 08:02 | OSF update |
| E2 | E2c meta-models locked | 12 Dec, 18:25 | lock commit |
| E2 | Test score hashes locked | 13 Dec, 07:13 | commit |
| E2 | Duplicate-session note filed | 13 Dec, 07:16 | OSF update, before labels were joined |

For E1 we have no record that fixes the test scores before the labels were joined: the score hashes were committed one minute after the join, together with the results. The models and cutoffs, however, were committed before any test prompt was scored, so the test scores could not depend on the labels.

| Item (registration 5fb7r) | Consequence for interpretation |
|---|---|
| Runtime fingerprints, E1 and E2 | The registered fingerprints included hashes (a build log, a compiled CUDA library) that change on every compilation, so no new session could reproduce them. Each part therefore compiled its backend once and reused it; before any model call every session checked the remaining runtime identity (model, tokenizer, packages, scorer, GPU and driver). We documented and filed both changes before any test result (OSF updates of 11 and 12 December 2026). Prompts, plans, scorer, models, metrics and decision rules are unchanged. |
| Cloud sessions, E2 | Sessions that reached the 11-hour limit were continued for the remaining shards only. Five duplicate sessions, cancelled while queued by a method that did not stop them, may have run in the background; their outputs were never downloaded or used. We filed this note on 13 December 2026, after the test scores were hashed and before labels were joined. |
| SUP features, E2c | The E2c meta-models were first fitted, and locked before the test calls, on baseline features whose SUP-LR columns came by mistake from the source study's fit (tolerance 10⁻⁴) instead of the registered fit (cleaned bank, tolerance 10⁻⁸). We found the error after the first E2 test tables, committed a correction plan before recomputing, and refitted both meta-models on validation only with the registered SUP files; the selected penalty and cutoffs did not change. The corrected fit thus came after test labels had been joined for the first run, although it used no test information. Devign ΔMCC moved from +0.00938 to +0.00937, ReVeal did not change, and no decision changed. We documented the correction in the repository on 13 and 14 December 2026 and filed it as an OSF update. |
| Prior exposure, E2 | Gemma-4 metrics on the same test functions were available from the August runs (above). |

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

**Table B. Selected paired test contrasts.** Values are differences in the stated direction with 95% paired cluster bootstrap intervals and the ledger verdict at the specified margin δ. The MCC rows also show raw two-sided McNemar p and Holm-adjusted p. For comparisons that keep their cutoffs under both policies, we show the Holm value from the retrospective family. AUROC uses continuous scores. No bootstrap draw degenerated for the rows shown. *Direction:* Δ is the first arm minus the second, as written in the Contrast column. *Cutoffs:* “registered” and “retrospective” are the two B0/B1 threshold sets; “locked” is each arm’s validation cutoff, applied unchanged on test; AUROC needs no cutoff. *Holm:* column `mcnemar_p_holm_available_*`, adjusting 22 MCC comparisons (11 per dataset) within each threshold policy. *Source:* [analysis ledger `contrasts.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/contrasts.csv) at commit bc4b745, rows with partition `full` and seed 42; the ledger stores Δ as `arm_b − arm_a`. *Seen before registration* lists the arms whose test MCC and AUROC we had inspected before the OSF registration. Contrasts between two such arms are analyses of existing data. The retrospective thresholds were selected on validation after this exposure. The SUP-LR rows show the registered fit (source above) and the refit on the cleaned retrieval bank (`reproduction/donor_sup_tol1e8_20261207/pa1_donor_sup_tol1e8/contrasts.csv`).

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

![Devign ROC curves](figures/fig_roc_devign.png)
![ReVeal ROC curves](figures/fig_roc_reveal.png)

*Figure 1. ROC curves for selected prompt arms and the supervised logistic anchor on each official test set. The diagonal marks chance ranking.*

### 4.2 Demonstration effects (RQ2)

At the locked B2 cutoffs, flipping the demonstration label produced net sensitivities of 20.28 percentage points [18.75, 21.76] on Devign and 10.69 [9.15, 12.25] on ReVeal (95% CIs). The flip changed 554 and 243 predictions, respectively. Repeating B2 changed none of the 5,006 predictions. Devign’s interval lies above the specified 15-point threshold, and ReVeal’s lies below it.

**Table C. Demonstration label sensitivity at the locked B2 thresholds.** The CI is for the net percentage-point change, obtained by subtracting the repeat change rate from the flip change rate. *Cutoff:* the B2 validation lock, which B2-flip and B2-rep inherit; a change is a prediction that differs from B2 at that cutoff. *Source:* [analysis ledger `sensitivity.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/sensitivity.csv) at commit bc4b745, rows with partition `full` and mode `locked_B2`. The kit’s `table_C_sensitivity.csv` uses the common 0.5 cutoff instead and gives different counts. B2 test metrics were inspected before registration. Of the 2,732 Devign B2-flip predictions, 225 come from a pre-registration run whose raw labels we viewed; the remaining Devign and all ReVeal B2-flip and B2-rep predictions were produced after registration.

| Dataset | N | B2 threshold | Flip changes | Repeat changes | Net percentage points [95% CI] |
|---|---:|---:|---:|---:|---:|
| Devign | 2,732 | 0.70 | 554 | 0 | 20.28 [18.75, 21.76] |
| ReVeal | 2,274 | 0.12 | 243 | 0 | 10.69 [9.15, 12.25] |

For B2−B2-rand and B2-nolabel−B1, both datasets had AUROC upper bounds below 0.02 (Table B). On ReVeal, the seed 44 comparison used a single runtime contract and gave B2−B2-rand ΔAUROC of −0.0087 [−0.0304, 0.0142]. B2-labelonly exceeded B1 by 0.0128 [0.0050, 0.0204] AUROC on Devign and 0.0165 [0.0041, 0.0294] on ReVeal. Both point estimates fall below 0.02. 

The registered H2.2 criterion required B2-labelonly to recover at least 80% of the AUROC gain from B1 to B2. The estimated B2 minus B1 difference was −0.0030 on Devign (95% CI −0.0186 to 0.0122) and −0.0179 on ReVeal (−0.0400 to 0.0041). Both estimates were negative and both intervals included zero. The recovery fraction therefore has a near-zero denominator and cannot support the intended interpretation as a fraction of a positive gain. In a supplementary post-registration analysis, we assessed equivalence between B2-labelonly and B2 within an AUROC margin of 0.02. The upper bounds for the absolute difference were 0.0345 on Devign and 0.0588 on ReVeal, exceeding the margin on both datasets. This analysis leaves equivalence unestablished. The other two components of H2.2 met their specified AUROC upper-bound criteria.


### 4.3 Graph effects (RQ3)

Adding the graph to B0 changed AUROC by −0.0070 [−0.0197, 0.0057] on Devign and +0.0101 [−0.0092, 0.0287] on ReVeal (95% CIs), ruling out a 0.02 gain on Devign only. The B1−B1-shuf contrast led to the same decision on both datasets (Table B). B1-full reached AUROC of 0.5311 on Devign and 0.5782 on ReVeal, compared with 0.5335 and 0.5841 for B1. The B1-full test run uses the corrected renderer, which reproduces the validation prompts behind its cutoffs (Section 3.5). Because the correction was made after test exposure, we report this comparison descriptively and give no interval. Appendix B reports B1-H2 by evidence availability.

### 4.4 Ranking and operating points (RQ4)

Adding a retrieved example raised the positive prediction rate at the shared cutoff of 0.5, while the B2−B1 ΔAUROC intervals contained zero (Devign −0.0030 [−0.0186, 0.0122], ReVeal −0.0179 [−0.0400, 0.0041]). Positive prediction rates rose from 46.63% to 65.08% on Devign and from 27.13% to 46.00% on ReVeal. The highest AUROC among the evaluated LLM arms was 0.6005 for B2-labelonly on ReVeal, below the specified ceiling of 0.62.

![Devign operating points](figures/fig_operating_points_devign.png)
![ReVeal operating points](figures/fig_operating_points_reveal.png)

*Figure 2. Positive prediction rate versus MCC at the common 0.5 decision rule for seed-42 prompt arms. Each panel shows one dataset.*

### 4.5 Supervised baselines and incremental value (RQ5)

Under the registered fit, SUP-LR exceeded B2 by 0.1593 MCC [0.0952, 0.2267] on Devign and 0.1939 [0.1136, 0.2714] on ReVeal (95% CIs). After the refit on the cleaned retrieval bank, the differences were 0.1534 [0.0891, 0.2206] and 0.1771 [0.1048, 0.2493] MCC, and 0.1261 [0.0872, 0.1674] and 0.1773 [0.1219, 0.2322] AUROC. All intervals lie well above zero. SUP-LR reached AUROC of 0.6559 (registered fit) and 0.6566 (refit) on Devign, and 0.7709 and 0.7435 on ReVeal; only ReVeal met the separate AUROC criterion of 0.68. The MCC estimates sit close to the 0.15 margin and the intervals are wide, so we do not read the margin itself as decisive: across the four SUP-LR fits in the reproduction package, the Devign estimate ranges from 0.1425 to 0.1593. When we added the B2 score to P_pre’s feature set, the shared-threshold intervals ruled out an MCC gain of 0.02 (Table D).

**Table D. Value of the B2 score after the query.** Both models in each row use the same cutoff selected on P_pre validation predictions.

| Dataset | Shared τ | P_pre MCC | P_post MCC | ΔMCC P_post − P_pre [95% CI] |
|---|---:|---:|---:|---:|
| Devign | 0.53 | 0.2866 | 0.2850 | −0.0016 [−0.0107, 0.0075] |
| ReVeal | 0.20 | 0.3769 | 0.3690 | −0.0078 [−0.0169, −0.0010] |

Applying the P_pre validation cutoff to both models gave ΔMCC(P_post − P_pre) of −0.0016 on Devign and −0.0078 on ReVeal. The ranking of the same functions also changed little. ΔAUROC was −0.0015 on Devign (95% CI −0.0040 to 0.0012) and −0.0004 on ReVeal (−0.0017 to 0.0009). These estimates describe the addition of a single B2 score to the registered baseline. With a separate cutoff for each model, the ReVeal ΔMCC interval had an upper bound of 0.0260 and still allowed a 0.02 gain.


Relative to the gate on the full test sets, B2 repaired 400 Devign errors and 164 ReVeal errors, while introducing 716 and 875 errors, respectively. The registered 95th percentiles of repairs by the matched random expert were 464.0 and 173.3, so neither repair count exceeded the random reference. Always-negative and always-positive experts on Devign repaired 764 and 257 cases and harmed 998 and 713, respectively. On ReVeal the corresponding repair/harm counts were 201/116 and 114/1,843. The oracle that selects a correct decision when either model is right attained 77.27% and 93.36% accuracy, against gate accuracies of 62.63% and 86.15%.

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

We explored whether Qwen scores obtained under several prompt variants could add information to a supervised classifier. PQVE uses 34 features available before querying the LLM. LAVE adds ten scores aggregated from 14 calls per function, three B2-derived signals, and 102 interactions between those signals and the 34 baseline features. Each model uses logistic regression, with the L2 penalty selected on grouped three-fold validation and a separate MCC cutoff selected from out-of-fold validation scores. The primary specification for this exploratory analysis uses a uniform penalty (pen1) and a SUP-LR component fitted to the cleaned donor bank with a tolerance of 10⁻⁴.

**Table E.** Model differences with 95% confidence intervals. MCC uses a separate validation-selected cutoff for each model. Paired bootstrap intervals use 5,000 draws over commits on Devign and source files on ReVeal. 149 denotes full LAVE, 47 denotes LAVE without interaction features, and 34 denotes PQVE.

| Dataset | Contrast | ΔAUROC | ΔAP | ΔMCC |
|---|---|---:|---:|---:|
| Devign | 149 − 34 | +0.0230 [+0.0099, +0.0367] | +0.0149 [-0.0027, +0.0327] | +0.0613 [+0.0275, +0.0941] |
| ReVeal | 149 − 34 | +0.0267 [+0.0066, +0.0467] | +0.1295 [+0.0833, +0.1713] | +0.0701 [+0.0227, +0.1174] |
| Devign | 149 − 47 | +0.0083 [-0.0022, +0.0186] | -0.0038 [-0.0192, +0.0117] | +0.0136 [-0.0163, +0.0428] |
| ReVeal | 149 − 47 | +0.0171 [-0.0034, +0.0375] | +0.0794 [+0.0390, +0.1142] | +0.0426 [-0.0008, +0.0867] |
| Devign | 47 − 34 | +0.0147 [+0.0062, +0.0230] | +0.0187 [+0.0086, +0.0287] | +0.0477 [+0.0203, +0.0741] |
| ReVeal | 47 − 34 | +0.0097 [-0.0018, +0.0214] | +0.0501 [+0.0324, +0.0692] | +0.0274 [-0.0061, +0.0603] |

[Archived estimates, LAVE/PQVE](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/evaluating/results/pen1/benchmark.json) · [149/47/34](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen1/benchmark.json).

LAVE exceeded PQVE in AUROC by 0.0230 on Devign and 0.0267 on ReVeal. The corresponding MCC gains were 0.0613 and 0.0701. All four 95% intervals lay above zero. To assess the contribution of the interaction features, we compared the full 149-feature model with its 47-feature version. Under pen1, ReVeal AP increased by 0.0794 (95% CI 0.0390 to 0.1142). The other intervals for the 149-versus-47 comparison included zero. Under a tenfold relative penalty on the interactions (pen10), adding interactions increased AUROC by 0.0143 on Devign (0.0073 to 0.0215) and 0.0154 on ReVeal (0.0062 to 0.0244). The measured contribution of the interaction features thus varied with the metric and the penalty. These test sets had already been examined during method development. Section 4.8 reports the registered evaluation of a reduced configuration with eight LLM calls per function on new data, and Section 4.9 refits that configuration with Gemma-4 scores on Devign and ReVeal.

### 4.8 Registered test on PrimeVul (E1)

All 8,848 test calls returned finite scores. In 38 B0 responses and in one response each of B1, B1-full, B2-flip and B2-nolabel the first token was not a digit, but the label-token logits were still finite. Validation selected C = 0.001 for all three models and cutoffs of 0.53 (PQVE34), 0.49 (LAVE45) and 0.48 (LAVE147).

LAVE147 reached an MCC of 0.0755 and PQVE34 one of 0.0802, a difference of −0.0047 (95% CI [−0.0478, 0.0376]). The interval contains zero and extends above 0.02, so the registered rule classifies the result as inconclusive: the data neither show the specified gain of 0.02 nor rule it out, and they also allow a loss of about the same size. The half-width of the interval, 0.0427, is more than twice the margin, which limits the precision of the estimate; re-running the same 553 pairs would add no independent observations. On this evidence there is no basis for using LAVE in place of the supervised model. All three models ranked functions only slightly better than chance (AUROC 0.560 to 0.574, Table F). Adding the eight LLM scores to PQVE (45 − 34) raised AUROC by 0.0096 [0.0035, 0.0156] and AP by 0.0086 [0.0022, 0.0146] without a clear MCC change. Adding the 102 interactions (147 − 45) produced no MCC, AUROC or AP difference whose interval excluded zero.

At the pair level the meta-model moved in two opposite directions (secondary, registered as descriptive). LAVE147 classified both functions of a pair correctly in 11.0% of pairs, against 6.1% for PQVE34 (+4.9 points [1.6, 8.1]). It scored the vulnerable function above its patch in 64.6% of pairs, against 73.2% for PQVE34 (−8.6 points [−13.3, −4.2]); for pair-rank, chance is 50%. For context, the PrimeVul authors report pair-correct rates of 5.14% for GPT-4 with two-shot prompting and 12.94% with chain-of-thought prompting on their paired test functions (their Table VIII), which differ from our 553 cleaned pairs. Pair-correct depends on how many functions a model predicts as vulnerable, and the three models placed their cutoffs very differently (Section 4.10): PQVE34 predicted 15.4% of test functions as vulnerable, LAVE147 67.9%. Restricting the test set to pairs with complete graphs gave ΔMCC −0.0041 [−0.0479, 0.0399], and removing pairs with near duplicates of training code gave −0.0205 [−0.0638, 0.0222] (Appendix F). Two registered sensitivity analyses are descriptive (secondary). Refitting LAVE147 with an interaction penalty of 10 (C = 0.001, cutoff 0.49) gave ΔMCC +0.0254 [−0.0135, 0.0637] and ΔAUROC +0.0147 [0.0076, 0.0221] against PQVE34, and applying PQVE34's cutoff of 0.53 to all models gave ΔMCC +0.0113 [−0.0296, 0.0528]; at this shared cutoff LAVE147 predicted 19.3% of functions as vulnerable and still classified both members of a pair correctly more often (+4.2 points [1.4, 6.9]) ([source](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/0c71f82/docs/osf/e1_sensitivity_20261213/e1_sensitivity_metrics.csv)). Both MCC intervals still contain zero and 0.02. The MCC gains in Table E (+0.0613 and +0.0701 with 14 calls on Devign and ReVeal, whose test sets had been examined during development) therefore did not carry over to new data under the eight-call configuration. The smaller number of calls does not explain this. A descriptive bridge on the Devign and ReVeal test sets, with the same SUP features, penalty and cutoff rule for both configurations, gave ΔMCC (14 − 8 calls) of −0.0013 [−0.0120, 0.0084] and +0.0041 [0.0000, 0.0092], and the eight-call LAVE147 still exceeded PQVE34 by +0.0612 [0.0278, 0.0942] and +0.0696 [0.0196, 0.1170] ([source](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/bridge_14v8_20261213/exact_frozen8/bridge_14v8_test.csv)). Section 4.10 extends this bridge to the models without interactions and applies the Devign and ReVeal models to PrimeVul.

**Table F. E1 on the PrimeVul test split (1,106 functions, 553 pairs, 541 commits).** Each model uses its own validation-selected cutoff for MCC and pair-correct. Pair-rank counts ties as one half. Intervals are 95% paired cluster-bootstrap percentiles over commits (5,000 draws, seed 20261117); only the LAVE147 − PQVE34 MCC row is the registered primary outcome. *Source:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `all`.

| Model or contrast | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0.0802 [0.0532, 0.1092] | 0.5596 [0.5497, 0.5709] | 0.5588 [0.5485, 0.5741] | 0.0615 [0.0417, 0.0826] | 0.7315 [0.6956, 0.7676] |
| LAVE45 | 0.0961 [0.0692, 0.1257] | 0.5692 [0.5578, 0.5822] | 0.5675 [0.5549, 0.5844] | 0.1067 [0.0820, 0.1341] | 0.6926 [0.6545, 0.7315] |
| LAVE147 | 0.0755 [0.0417, 0.1093] | 0.5741 [0.5565, 0.5920] | 0.5640 [0.5464, 0.5872] | 0.1103 [0.0848, 0.1369] | 0.6456 [0.6047, 0.6853] |
| LAVE147 − PQVE34 | −0.0047 [−0.0478, +0.0376] | +0.0145 [−0.0013, +0.0295] | +0.0052 [−0.0137, +0.0246] | +0.0488 [+0.0164, +0.0806] | −0.0859 [−0.1325, −0.0415] |
| LAVE147 − LAVE45 | −0.0206 [−0.0579, +0.0169] | +0.0049 [−0.0093, +0.0185] | −0.0035 [−0.0210, +0.0158] | +0.0036 [−0.0251, +0.0325] | −0.0470 [−0.0909, −0.0036] |
| LAVE45 − PQVE34 | +0.0159 [−0.0235, +0.0553] | +0.0096 [+0.0035, +0.0156] | +0.0086 [+0.0022, +0.0146] | +0.0452 [+0.0127, +0.0785] | −0.0389 [−0.0744, −0.0036] |

### 4.9 Second model family on Devign and ReVeal (E2)

All 85,094 Gemma calls returned a digit with finite logits. Validation cutoffs were 0.03 (B0) and 0.97 (B2) on Devign and 0.99 and 0.61 on ReVeal. The refitted meta-models used cutoffs of 0.45 (LAVE147) and 0.46 (PQVE34) on Devign and 0.16 for both on ReVeal. Table G lists the six registered contrasts. None met its decision rule, and every Holm-adjusted p-value equals 1; this does not imply that the effects are zero, as the E2a intervals show.

*E2a.* Unlike Qwen (Section 4.1), Gemma ranked vulnerable functions better with the full prompt than with the source-only prompt. ΔAUROC was +0.0226 [0.0101, 0.0349] on Devign and +0.0487 [0.0245, 0.0728] on ReVeal, and the ReVeal interval lies entirely above the 0.02 margin. ΔMCC at the validation cutoffs was +0.0199 [−0.0100, 0.0502] and +0.0095 [−0.0269, 0.0471]. The registered hypothesis that both differences stay below their margins was therefore not supported. Per-arm AUROC (Table H, descriptive) rises mainly when the labeled retrieved example is added (B2 − B1, Section 4.10). Adding the graph had no consistent effect: B1-full − B0 was −0.0109 [−0.0188, −0.0030] on Devign and +0.0151 [0.0005, 0.0290] on ReVeal.

*E2b.* Flipping only the example label changed 9.22% of Devign and 12.53% of ReVeal predictions at the locked B2 cutoff, and repeating the identical prompt changed none. The net sensitivity intervals lie above zero but below the registered 15-point threshold. Gemma thus responds to the example label, as Qwen does, but on Devign about half as often (Qwen: 20.28 points), and mostly in the opposite direction (Section 4.10). With the flipped label, AUROC fell to 0.5447 on Devign and 0.5393 on ReVeal, below the source-only prompt.

*E2c.* LAVE147 and PQVE34 refitted on Gemma validation scores differed in MCC by +0.0094 [−0.0163, 0.0347] on Devign and −0.0122 [−0.0511, 0.0268] on ReVeal. Both intervals contain zero and 0.02, so the contrast is inconclusive on both datasets. These values come from the corrected fit (Section 3.6); the first run gave +0.0094 [−0.0163, 0.0349] on Devign and the same ReVeal value. The AUROC differences were −0.0035 and +0.0110, and both intervals contain zero (Table H). With Gemma scores on Devign and ReVeal, as with Qwen scores on PrimeVul, the meta-model did not reproduce the gains of the exploratory Table E.

**Table G. Registered E2 contrasts with Gemma-4-26B-A4B-it.** E2a combines its two one-sided p-values by their maximum, so both rows share one p-value. Net flip − repeat is in percentage points. p-values are one-sided null-centred cluster-bootstrap approximations; Holm adjusts the six comparisons. Intervals use 5,000 draws over commits (Devign, 2,068 clusters) and source files (ReVeal, 646 clusters). *Source:* [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/7a6e541/docs/osf/e2_test_results_20261213/table_E2.csv) for E2a and E2b; [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/table_E2.csv) of the corrected fit for E2c.

| Dataset | Contrast | Quantity | Estimate [95% CI] | Raw p | Holm p | Rule met |
|---|---|---|---:|---:|---:|---|
| Devign | E2a | ΔAUROC (B2 − B0) | +0.0226 [+0.0101, +0.0349] | 0.674 | 1.000 | No |
| Devign | E2a | ΔMCC (B2 − B0) | +0.0199 [−0.0100, +0.0502] | 0.674 | 1.000 | No |
| Devign | E2b | Net flip − repeat, points | 9.22 [8.06, 10.43] | 1.000 | 1.000 | No |
| Devign | E2c | ΔMCC (LAVE147 − PQVE34) | +0.0094 [−0.0163, +0.0347] | 0.226 | 1.000 | No |
| ReVeal | E2a | ΔAUROC (B2 − B0) | +0.0487 [+0.0245, +0.0728] | 0.991 | 1.000 | No |
| ReVeal | E2a | ΔMCC (B2 − B0) | +0.0095 [−0.0269, +0.0471] | 0.991 | 1.000 | No |
| ReVeal | E2b | Net flip − repeat, points | 12.53 [10.86, 14.23] | 0.999 | 1.000 | No |
| ReVeal | E2c | ΔMCC (LAVE147 − PQVE34) | −0.0122 [−0.0511, +0.0268] | 0.745 | 1.000 | No |

**Table H. Descriptive Gemma test metrics.** AUROC of each prompt arm, and AUROC, AP and MCC of the refitted meta-models at their locked cutoffs. Intervals are 95% cluster-bootstrap percentiles (5,000 draws) and are not part of the registered family; the MCC estimates equal those behind Table G. B2-rep reproduces B2 exactly. *Source:* [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/c33414c/docs/osf/e2_test_results_20261213/descriptive/e2_descriptive_test.csv) for the prompt arms; [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/e2_descriptive_test.csv) of the corrected fit for the meta-models.

| Quantity | Devign | ReVeal |
|---|---:|---:|
| AUROC B0 | 0.5670 [0.5409, 0.5937] | 0.5585 [0.5052, 0.6129] |
| AUROC B1 | 0.5593 [0.5331, 0.5860] | 0.5702 [0.5198, 0.6208] |
| AUROC B1-full | 0.5561 [0.5296, 0.5825] | 0.5735 [0.5237, 0.6242] |
| AUROC B2 | 0.5896 [0.5657, 0.6147] | 0.6071 [0.5587, 0.6561] |
| AUROC B2-flip | 0.5447 [0.5188, 0.5709] | 0.5393 [0.4866, 0.5924] |
| AUROC B2-rep | 0.5896 [0.5657, 0.6147] | 0.6071 [0.5587, 0.6561] |
| AUROC B2-labelonly | 0.5710 [0.5450, 0.5971] | 0.5819 [0.5327, 0.6328] |
| AUROC B2-nolabel | 0.5650 [0.5391, 0.5914] | 0.5912 [0.5415, 0.6418] |
| AUROC B2-rand | 0.5593 [0.5332, 0.5855] | 0.5706 [0.5208, 0.6214] |
| AUROC PQVE34 | 0.7123 [0.6865, 0.7380] | 0.7839 [0.7372, 0.8263] |
| AUROC LAVE147 | 0.7089 [0.6823, 0.7352] | 0.7949 [0.7512, 0.8345] |
| AP PQVE34 | 0.6850 [0.6491, 0.7208] | 0.3369 [0.2798, 0.4030] |
| AP LAVE147 | 0.6768 [0.6402, 0.7125] | 0.3573 [0.2947, 0.4299] |
| MCC PQVE34 | 0.2820 [0.2390, 0.3242] | 0.3368 [0.2740, 0.3974] |
| MCC LAVE147 | 0.2913 [0.2468, 0.3355] | 0.3245 [0.2578, 0.3873] |
| ΔAUROC (LAVE147 − PQVE34) | −0.0035 [−0.0120, +0.0051] | +0.0110 [−0.0066, +0.0321] |
| ΔAP (LAVE147 − PQVE34) | −0.0082 [−0.0217, +0.0064] | +0.0204 [−0.0174, +0.0631] |

### 4.10 Exploratory analyses after the registered results

The analyses in this section were specified in a rules file committed before each of them read test labels, but after the registered E1 and E2 results were known. They are exploratory and descriptive: none changes a registered estimate, interval or decision. Intervals are 95% cluster-bootstrap percentiles (5,000 draws, seed 20261117) and are not adjusted for multiplicity. *Source:* `docs/osf/cpu_analyses_20261214/` in the LAVE repository, with the rules in `RULES.md`.

**Where the components change ranking (Devign and ReVeal).** Table I splits the full-prompt difference into the graph step and the example step for both configurations, on the same prompts and test functions. The configurations differ mainly at the example step. Within the Gemma configuration, B2 also exceeded B2-rand (+0.0303 [0.0205, 0.0406] and +0.0365 [0.0184, 0.0554]), B2-nolabel (+0.0246 and +0.0159, lower bound on ReVeal 0.0013) and B2-labelonly (+0.0185 and +0.0253); within the Qwen configuration, only B2 − B2-labelonly on ReVeal excluded zero, and it was negative (−0.0344 [−0.0588, −0.0103]). With the flipped label, the AUROC point estimates fell below those of the source-only prompt in both configurations, and two of the four intervals exclude zero (B2-flip − B0: Qwen −0.0165 [−0.0339, 0.0010] and −0.0479 [−0.0777, −0.0194]; Gemma −0.0223 [−0.0340, −0.0106] and −0.0192 [−0.0418, 0.0033]). Both configurations received identical prompts, retrieved examples and truncation in every arm (prompt hashes match for all IDs).

**Table I. ΔAUROC by prompt step on Devign and ReVeal test.** Differences between the configurations combine the model, the system instruction and the runtime (Section 3.6).

| Dataset | Step | Qwen | Gemma | Gemma − Qwen |
|---|---|---:|---:|---:|
| Devign | Graph (B1 − B0) | −0.0070 [−0.0197, 0.0057] | −0.0076 [−0.0159, 0.0005] | −0.0006 [−0.0149, 0.0137] |
| Devign | Example (B2 − B1) | −0.0030 [−0.0186, 0.0122] | +0.0302 [0.0210, 0.0399] | +0.0332 [0.0158, 0.0508] |
| Devign | Full (B2 − B0) | −0.0100 [−0.0280, 0.0078] | +0.0226 [0.0101, 0.0349] | +0.0326 [0.0115, 0.0535] |
| ReVeal | Graph (B1 − B0) | +0.0101 [−0.0092, 0.0287] | +0.0117 [−0.0035, 0.0264] | +0.0016 [−0.0171, 0.0201] |
| ReVeal | Example (B2 − B1) | −0.0179 [−0.0400, 0.0041] | +0.0370 [0.0186, 0.0560] | +0.0549 [0.0283, 0.0817] |
| ReVeal | Full (B2 − B0) | −0.0079 [−0.0357, 0.0183] | +0.0487 [0.0245, 0.0728] | +0.0565 [0.0265, 0.0877] |

**Direction of label-flip changes.** Table J counts, among predictions that changed when only the example label was flipped, those that moved to the new label and those that moved away from it. The Qwen configuration mostly moved away from the new label, and the Gemma configuration mostly moved toward it, most clearly on ReVeal. Repeating B2 changed no prediction in either configuration. On PrimeVul, the Qwen prompt arms have no locked cutoffs, so we count changes at 0.5 and have no repeat run. The label of the retrieved example alone, used as a prediction without calling the model (for a binary score, AUROC equals balanced accuracy), gave AUROC 0.548 on Devign, 0.546 on ReVeal and 0.542 on PrimeVul, against 0.530, 0.566 and 0.495 for Qwen B2 and 0.590 and 0.607 for Gemma B2. These counts describe how the two configurations respond to the label; they do not identify a mechanism.

**Table J. Prediction changes when the example label is flipped.**

| Dataset | Configuration (cutoff) | Changed / n | Toward new label | Away from new label |
|---|---|---:|---:|---:|
| Devign | Qwen (locked) | 554 / 2,732 | 40 | 514 |
| ReVeal | Qwen (locked) | 243 / 2,274 | 56 | 187 |
| PrimeVul | Qwen (0.5) | 174 / 1,106 | 7 | 167 |
| Devign | Gemma (locked) | 252 / 2,732 | 160 | 92 |
| ReVeal | Gemma (locked) | 285 / 2,274 | 259 | 26 |

Gemma's locked cutoffs lie far from 0.5 (0.03 and 0.97 on Devign, 0.99 and 0.61 on ReVeal), but its positive prediction rates at the locked cutoffs differ from those at 0.5 by only 0.01 to 0.07, which indicates that most of its scores lie close to 0 or 1.

**Qwen prompt arms on PrimeVul.** At the function level, the eight Qwen arms reached AUROC between 0.495 (B2) and 0.530 (B2-labelonly). B2 ranked lower than B0 (−0.016 [−0.029, −0.003]), B1, B2-rand, B2-nolabel and B2-labelonly, with intervals excluding zero. B3 was an optional analysis in the E1 plan and was not run on PrimeVul.

**Pair states in E1.** Each PrimeVul pair is in one of four states at a cutoff: both functions correct (C), both wrong (R), both predicted vulnerable (P) or both predicted non-vulnerable (N). At their own cutoffs PQVE34 had 34 / 2 / 67 / 450 pairs in these states and LAVE147 61 / 22 / 334 / 136. Most of the change from PQVE34 to LAVE147 is a move from N to P (241 of the 450 N pairs), which follows from the different positive prediction rates (15.4% and 67.9%). The number of pairs on the same side of the cutoff fell from 517 to 470, and both C and R increased. Pair-rank equals the share of C pairs plus the within-pair ranking credit from same-side pairs (R pairs always score 0): 0.0615 + 0.6700 for PQVE34 and 0.1103 + 0.5353 for LAVE147. The loss in pair-rank therefore comes from the same-side pairs (−13.5 points [−18.6, −8.2] in their credit), which outweighs the gain in C pairs. More pairs on opposite sides of the cutoff does not mean that the two scores of a pair are far apart: the median absolute score difference within a pair was 0.0039 for PQVE34 and 0.0102 for LAVE147.

**Function length (B4).** On the validation pairs the vulnerable function was shorter than its patch in 455 of 551 pairs, so before reading test labels we locked the rule "rank the shorter function as vulnerable". On the test pairs this rule reached a pair-rank of 0.852, above PQVE34 (0.731), LAVE45 (0.693) and LAVE147 (0.646). Table K splits pair-rank by the length difference. All models ranked pairs much better when the patch was longer; when it was shorter, their intervals contain 0.5. The length rule scores 1, 0 and 0.5 in the three groups by construction. The dependence on length differs from the direction reported by Bian et al. for fine-tuned detectors, which tended to rank longer fixes above the vulnerable function; in both cases pair-level ranking on PrimeVul depends strongly on the length difference within a pair.

**Table K. Pair-rank by length difference on PrimeVul test.** Length is the token count of the stripped function. 60 pairs contain at least one function truncated at 3,000 tokens.

| Group | Pairs | PQVE34 | LAVE147 | LAVE147 − PQVE34 |
|---|---:|---:|---:|---:|
| Patch longer | 455 | 0.791 [0.754, 0.828] | 0.677 [0.635, 0.720] | −0.114 [−0.164, −0.064] |
| Patch shorter | 66 | 0.439 [0.318, 0.559] | 0.530 [0.409, 0.652] | +0.091 [−0.031, 0.215] |
| Equal length | 32 | 0.484 [0.313, 0.656] | 0.438 [0.281, 0.594] | −0.047 [−0.281, 0.188] |
| Pair with truncation | 60 | 0.658 [0.533, 0.775] | 0.650 [0.517, 0.767] | −0.008 [−0.183, 0.158] |
| No truncation | 493 | 0.740 [0.701, 0.778] | 0.645 [0.603, 0.688] | −0.095 [−0.142, −0.047] |

**Transfer of the Devign and ReVeal models to PrimeVul (A5).** We applied the PQVE34 and LAVE147 models fitted on Devign or ReVeal, with their source normalisation and cutoffs, to the PrimeVul test functions without refitting. Before reading PrimeVul labels we checked that the replicated pipeline reproduced the source models' Devign and ReVeal test AUROC to 10⁻¹². The transferred models ranked PrimeVul functions at or below chance (AUROC 0.454 to 0.499; pair-rank 0.316 to 0.529), and every interval for transferred minus PrimeVul-fitted AUROC, MCC and pair-rank lay below zero. The source cutoffs gave positive prediction rates from 0.19 to 0.93. Three departures from the registered wording apply: the PrimeVul CodeT5 embeddings were recomputed with the same checkpoint; the LLM block of LAVE147 uses the eight E1 Qwen scores on PrimeVul, so LAVE147 is not transferred unchanged; and LAVE45 had no pre-registration weights and was not transferred.

**Interactions and the number of calls (A1).** We added the models without interaction features (LAVE47 with 14 calls and LAVE45 with eight) to the bridge of Section 4.8, after checking that all 18 existing bridge rows per dataset were reproduced exactly. With the other components fixed, 47 − 45 did not differ in AUROC on either dataset (+0.001 [−0.001, 0.002] and +0.002 [−0.007, 0.011]); on ReVeal, the 14-call version had lower MCC (−0.030 [−0.058, −0.003]) and AP (−0.015 [−0.027, −0.003]). The interactions raised ReVeal AP (149 − 47: +0.080 [0.039, 0.115]; 147 − 45: +0.064 [0.024, 0.101]) and left the Devign intervals around zero. The selected penalties (0.01 or 0.05) were not at the grid edge. This bridge tests only part of why Table E differs from E1 and E2, because those configurations also differ in their feature sets and data.

**Project overlap (A4).** With the available metadata, 17 PrimeVul test pairs (Chromium 7, QEMU 7, FFmpeg 3) belong to projects also present in Devign or ReVeal, and 536 pairs could not be classified, mainly because the Debian part of ReVeal does not record package names. The matched group is too small for comparison (MCC 0.063 for PQVE34 and 0.000 for LAVE147; LAVE147 − PQVE34 pair-rank −0.118 [−0.353, 0.118]); in the unclassified group the MCC values were 0.081 and 0.078. Project overlap is distinct from code overlap, which the cleaning step had already removed (no test pair has a near duplicate in Devign or ReVeal), and from the project being present in PrimeVul's own training split (443 of 553 pairs). A team member checked 20 randomly sampled rows of the mapping and found no error. The main results use all 553 pairs.

## 5. Discussion

B2 predicted vulnerability more often than B1 at the shared cutoff, even though the paired AUROC intervals contained zero. Flipping the example label also changed classifications while leaving the target and example code fixed. Reporting AUROC alongside MCC or F1 makes it possible to distinguish changes in ranking from changes at a particular cutoff.

The raters favored retrieved examples for their code and functional similarity. On the full test sets, the AUROC intervals ruled out the specified gain over random examples. A larger review that labels the underlying defect mechanism could test whether that form of relevance is more informative than code similarity.

SUP-LR gives a reference for judging a model that sees only a prompt. Its practical position differs from the prompt's in two ways. It needs the labeled training split of the benchmark, which a zero- or one-shot prompt does not, and once fitted it costs one embedding pass per function, whereas LAVE needs eight to fourteen calls to a model with 26 to 30 billion parameters per function. On Devign and ReVeal, where training labels exist, SUP-LR reached AUROC 0.6559 and 0.7709, against 0.5305 and 0.5662 for Qwen B2 and 0.5896 and 0.6071 for Gemma B2. The prompt's advantage would lie in settings without labeled training data; our transfer analysis (Section 4.10) shows that the supervised models did not carry over from Devign and ReVeal to PrimeVul either. The shared-threshold meta-model tests the harder question of whether an LLM score adds information once a classifier has used its baseline features. The router results suggest that any selective use of B2 would require a policy that can identify likely repairs before querying. The oracle shows the room available under perfect knowledge of those repairs.

The registered extension qualifies two exploratory readings. On PrimeVul, the eight-call meta-model did not reproduce the MCC gains of Table E. Its scores ranked functions close to chance, and it separated the two members of a pair less well than the supervised model, although it classified both members correctly more often. Table E came from test sets already examined during development and from 14 calls per function, so the PrimeVul estimate is the more direct measure of what the method adds on new data, within its wide interval. With eight calls the meta-model gains about as much as with 14 on those development sets, so the gap reflects the new data rather than the number of calls. The Gemma results show that whether a labeled example helps ranking depends on the model: the same prompts that left Qwen's AUROC unchanged improved Gemma's, most clearly on ReVeal. Both models changed predictions when only the example label was flipped and never when the prompt was repeated, so sensitivity to the demonstration label holds across the two configurations, although its size and direction differ: Qwen mostly moved away from the flipped label and Gemma mostly toward it. Changes of either direction can leave AUROC unchanged, which is why the number of changed predictions alone does not show whether a prompt component helps. On PrimeVul, the simple length rule ranked pairs better than every fitted model, and all models ranked well only when the patch was longer than the vulnerable function. Pair-level results on this benchmark should therefore be read together with the length difference within each pair.

## 6. Threats to validity

**Internal validity.** We inspected test data before registration. The retrospective B0/B1 correction changes threshold-dependent results, particularly on Devign. ReVeal’s B2-rand runs for seeds 42 and 43 combine two runtime contracts. Seed 44 repeats the contrast under one runtime contract. We corrected the B1-full test renderer after test exposure. The corrected run matches the validation prompts, but the decision to rerun was made with test results in view, so the graph-budget comparison stays descriptive.

**Construct validity.** Function-level benchmark labels may contain errors or omit context from other functions. Filtering duplicates addresses identifiable training overlap. The common-cutoff positive prediction rate measures how often the model assigns the vulnerable label. The 30-case ratings mostly reflect functional similarity and leave mechanism relevance and label noise for a larger review.

**External and statistical validity.** We evaluated one quantized open-weight checkpoint, two benchmarks and one prompt budget. The original GPT-4 study also used a different evaluation sample. Graph comparisons on ReVeal still allow gains of the specified size. Appendix D reports older API runs as exploratory evidence because outputs could change for identical prompts and some provider responses were empty. The B3, B1-H2 and blind review findings describe the exploratory configurations and samples reported here.

**Registered extension.** E1 used one model and one prompt budget, and its decision rule concerns a single operating point; the wide interval leaves both a gain of 0.02 and a loss of similar size possible. Joern produced no graph for 56 PrimeVul test functions; the complete-graph subset gave the same conclusion. E2 reused test functions on which Gemma-4 metrics from an earlier hosted-API run had been seen, and its per-arm AUROC values and meta-model AUROC and AP differences are descriptive. In both parts we changed how the runtime identity was checked, and in E2 we handled duplicate cloud sessions; we filed these changes on OSF before the corresponding test results, and no analysed score came from a duplicate session. In E1 the test score hashes were committed one minute after the labels were joined (Table T); the locked models and cutoffs make the scores independent of the labels, but we have no earlier record of the scores themselves. All three E1 models selected the smallest penalty value on the grid. The exploratory analyses of Section 4.10 were specified before reading the labels they used, but after the registered results; in the project-overlap analysis, a team member checked 20 sampled rows of the project mapping after the analysis rather than before it, as planned, and found no error.

## 7. Conclusion

With quantized Qwen3-Coder-30B-A3B-Instruct on Devign and ReVeal, adding a program graph and a retrieved example to the source-only prompt did not improve ranking by the 0.02 AUROC margin; the paired intervals exclude that gain on both test sets. The same model changed about one in five Devign predictions and one in ten ReVeal predictions when only the example label was flipped, and none when the prompt was repeated. The full prompt thus shifts decisions in response to the example label without a matching gain in discrimination. The Devign MCC conclusion depends on the threshold set. A supervised classifier on frozen embeddings stayed well ahead, and adding the prompt’s score to a supervised meta-model did not reach a 0.02 MCC gain at a shared cutoff. These conclusions cover one checkpoint, one prompt construction and two benchmarks whose B0–B2 test metrics we saw before registration. A separately registered study tested them further. On 1,106 PrimeVul functions not used in development, an eight-call meta-model that combines prompt scores with supervised features showed no clear MCC difference from the supervised model alone (−0.0047 [−0.0478, 0.0376]). With Gemma-4 on Devign and ReVeal, the full prompt did improve ranking, label flips changed about one in ten predictions, and the meta-model again showed no clear difference. Whether graph and example context help therefore depends on the model configuration, and the meta-model's exploratory gains did not hold up in either registered test. Exploratory analyses add that the two configurations respond to a flipped label in opposite directions, and that on PrimeVul a rule that prefers the shorter function ranks pairs better than any fitted model. The protocol and analysis artifacts are available in the [OSF registration](https://osf.io/hpwyc/) (DOI 10.17605/OSF.IO/HPWYC) and the [project repository](https://github.com/kazunguyen/GRACE-summary); the extension is registered as [OSF 5fb7r](https://osf.io/5fb7r) (DOI 10.17605/OSF.IO/5FB7R), with locked inputs, weights and results in the [LAVE repository](https://github.com/HuuHieu03/lave-vulnerability-detection).

## References

1. Lu, G., Ju, X., Chen, X., Pei, W., and Cai, Z. (2024). GRACE: Empowering LLM-based software vulnerability detection with graph structure and in-context learning. *Journal of Systems and Software*, 212, 112031. [DOI](https://doi.org/10.1016/j.jss.2024.112031)
2. Zhou, Y., Liu, S., Siow, J., Du, X., and Liu, Y. (2019). Devign: Effective Vulnerability Identification by Learning Comprehensive Program Semantics via Graph Neural Networks. *NeurIPS*. [Paper](https://arxiv.org/abs/1909.03496)
3. Chakraborty, S., Krishna, R., Ding, Y., and Ray, B. (2022). Deep Learning Based Vulnerability Detection: Are We There Yet? *IEEE Transactions on Software Engineering*. [Paper](https://arxiv.org/abs/2009.07235)
4. Wang, Y., Wang, W., Joty, S., and Hoi, S. C. H. (2021). CodeT5: Identifier-aware Unified Pre-trained Encoder-Decoder Models for Code Understanding and Generation. *EMNLP*. [Paper](https://aclanthology.org/2021.emnlp-main.685/)
5. Min, S., et al. (2022). Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? *EMNLP*. [Paper](https://aclanthology.org/2022.emnlp-main.759/)
6. Ding, Y., et al. (2024). Vulnerability Detection with Code Language Models: How Far Are We? [Preprint](https://arxiv.org/abs/2403.18624)
7. Kaniewski, S., Krämer, T., Bächle, J., Enzweiler, M., Menth, M., and Heer, T. (2026). Retrieve, Reproduce, Reveal: Dissecting Retrieval-Augmented Software Vulnerability Detection. [Preprint](https://arxiv.org/abs/2609.37669)
8. Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., and Ma, T. (2023). Larger language models do in-context learning differently. [Preprint](https://arxiv.org/abs/2303.03846)
9. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
10. Google DeepMind (2026). Gemma 4 model card, gemma-4-26B-A4B-it. [Model card](https://huggingface.co/google/gemma-4-26B-A4B-it), Apache-2.0, accessed 13 December 2026.
11. Stoltman, A., Tang, J., and Cai, H. (2026). Representation Matters: An Empirical Study of Program Representations for LLM Vulnerability Reasoning. [Preprint](https://arxiv.org/abs/2606.25356)
12. Cichoń, M., and Dmitruk, B. (2026). A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks. NeurIPS 2026 Workshop. [Preprint](https://arxiv.org/abs/2609.32890)
13. Bian, Y., Li, S., Wang, H., Chen, Y., Yang, Z., and Cui, Z. (2026). Mitigating fix reversal: Counterfactual constraints for function-level vulnerability detection. [Preprint](https://arxiv.org/abs/2611.24489)

## Appendix A. Sensitivity to train overlap

After excluding exact and near matches to training code, B2−B0 ΔAUROC was −0.0204 [−0.0385, −0.0022] on Devign and −0.0242 [−0.0593, 0.0105] on ReVeal. Under the registered thresholds, ΔMCC was +0.0179 [−0.0211, 0.0573] and −0.0273 [−0.0695, 0.0168]. Under the retrospective thresholds, it was −0.0497 [−0.0940, −0.0049] and −0.0339 [−0.0737, 0.0068]. The overlap analysis preserves the conclusion that the AUROC intervals exclude a +0.02 gain, and the registered Devign MCC interval still permits a gain of 0.03.

On the filtered Devign set, both the ΔAUROC interval and the retrospective ΔMCC interval lie below zero, indicating lower B2 performance than B0 on these two metrics.

## Appendix B. Exploratory graph evidence and contrastive demonstrations

For B1-H2 relative to B1, the evidence-present groups gave ΔAUROC of +0.031 [−0.004, 0.065] (934 Devign functions) and +0.061 [−0.008, 0.127] (408 ReVeal functions). The corresponding evidence-missing estimates were +0.002 [−0.014, 0.019] and +0.002 [−0.020, 0.024]. The evidence groups have wide intervals, and the analysis is conditional on evidence availability.

The exploratory B3 configuration used one fixed demonstration pair per dataset. Relative to B2 at 0.5, its positive prediction rate changed by −1.10 and +17.02 percentage points on Devign and ReVeal. Its AUROC differences were +0.0047 [−0.0135, 0.0228] and −0.0369 [−0.0650, −0.0079]. These estimates describe the fixed-pair runs.

After the registered analysis, we reran the B3 family with a contrastive pair chosen for each target (B3v2). This rerun is exploratory and does not replace B3 in Table B or in any Holm-adjusted contrast. On Devign, a pair links a vulnerable training function to the non-vulnerable function that matches its patched version, reconstructed from fix commits. ReVeal has no commit metadata. There, each vulnerable training function is paired with the non-vulnerable function ranked highest by the GRACE retriever, so ReVeal pairs reflect code similarity and are not verified patches. A rule-based token edit script writes the key difference. Two AI-simulated reviewers screened the candidate pairs; this screening is not a human review and is separate from the blind review in Section 4.6. A length filter then kept 84 of 219 Devign pairs and 201 of 1,522 ReVeal pairs. For each target we used the pair with the highest mean token Jaccard similarity, chosen without labels. Validation cutoffs were locked before the test runs, and three of the four lay at the edge of the grid (Devign B3 0.03, B3-nodiff 0.01; ReVeal B3 0.99, B3-nodiff 0.72). Relative to B2, B3v2 changed AUROC by −0.0023 [−0.0201, 0.0151] on Devign and +0.0274 [−0.0001, 0.0545] on ReVeal. At the locked cutoffs, ΔMCC was −0.0546 [−0.0971, −0.0116] and +0.0207 [−0.0206, 0.0638]. The positive prediction rate changed by +28.7 and −25.2 percentage points. Flipping both demonstration labels changed 10.8% of Devign and 15.5% of ReVeal predictions relative to B3v2. B3v2 has no repeat run, so these figures are not net of run-to-run variation. On ReVeal, 176 test targets share a source file with their pair. [B3v2 deltas](https://github.com/kazunguyen/grace-diagnosis-and-lave/blob/cff656de88ca7622030d79048988dc08d1081d7c/GRACE/B3v2/evidence/b3_deltas.json) · [change log entry of 4 December](https://github.com/kazunguyen/GRACE-summary/blob/docs/phase1-consolidation-20261125/CHANGES_AFTER_PREREG.md)

## Appendix C. Budget sensitivity

| Dataset | Budget | Queries | Benefit BA | Random BA (mean) | Benefit repairs / harms |
|---|---:|---:|---:|---:|---:|
| Devign | 5% | 137 | 0.6448 | 0.6336 | 34 / 15 |
| Devign | 10% | 274 | 0.6475 | 0.6280 | 54 / 26 |
| Devign | 25% | 683 | 0.6444 | 0.6109 | 127 / 96 |
| ReVeal | 5% | 114 | 0.6643 | 0.6943 | 47 / 24 |
| ReVeal | 10% | 228 | 0.6402 | 0.6888 | 68 / 41 |
| ReVeal | 25% | 569 | 0.6065 | 0.6651 | 85 / 93 |

*The random baseline is the mean over 20 equal-budget draws. Repairs and harms compare the final routed prediction with the gate before routing.*

### Benign responses on the same routed IDs

At the 10% query budget on Devign, the baseline classifier alone achieved balanced accuracy of 0.6390. The learned benefit router with B2 predictions achieved 0.6475. Assigning a benign label to the same selected functions and retaining baseline predictions elsewhere gave 0.6418. The difference between B2 and the benign response on the selected functions was 0.0057 (95% CI −0.0046 to 0.0162). The corresponding values on ReVeal were 0.7030, 0.6402 and 0.5823. B2 exceeded the benign response on the same selected functions (difference 0.0578, 95% CI 0.0323 to 0.0854), while overall balanced accuracy fell relative to using the baseline classifier alone. This supplementary comparison evaluates the response used on routed functions. The original random-routing comparator changes which functions are selected at the same budget.

| Dataset | Budget | Selected | Gate BA | BA with B2 | BA with ALL-0 | B2 minus ALL-0 ΔBA [95% CI] |
|---|---:|---:|---:|---:|---:|---:|
| Devign | 0% | 0 | 0.6390 | 0.6390 | 0.6390 | +0.0000 [+0.0000 … +0.0000] |
| Devign | 5% | 137 | 0.6390 | 0.6448 | 0.6413 | +0.0035 [-0.0035 … +0.0105] |
| Devign | 10% | 274 | 0.6390 | 0.6475 | 0.6418 | +0.0057 [-0.0046 … +0.0162] |
| Devign | 25% | 683 | 0.6390 | 0.6444 | 0.6292 | +0.0152 [-0.0005 … +0.0310] |
| ReVeal | 0% | 0 | 0.7030 | 0.7030 | 0.7030 | +0.0000 [+0.0000 … +0.0000] |
| ReVeal | 5% | 114 | 0.7030 | 0.6643 | 0.6394 | +0.0248 [+0.0058 … +0.0458] |
| ReVeal | 10% | 228 | 0.7030 | 0.6402 | 0.5823 | +0.0578 [+0.0323 … +0.0854] |
| ReVeal | 25% | 569 | 0.7030 | 0.6065 | 0.5325 | +0.0740 [+0.0451 … +0.1055] |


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

## Appendix E. Sensitivity to the interaction penalty

**Table E-S.** Model differences with 95% confidence intervals. MCC uses a separate validation-selected cutoff for each model. Paired bootstrap intervals use 5,000 draws over commits on Devign and source files on ReVeal. 149 denotes full LAVE, 47 denotes LAVE without interaction features, and 34 denotes PQVE.

| Dataset | Contrast | ΔAUROC | ΔAP | ΔMCC |
|---|---|---:|---:|---:|
| Devign | 149 − 34 | +0.0290 [+0.0182, +0.0401] | +0.0292 [+0.0150, +0.0434] | +0.0428 [+0.0106, +0.0735] |
| ReVeal | 149 − 34 | +0.0251 [+0.0141, +0.0361] | +0.1096 [+0.0772, +0.1445] | +0.0396 [+0.0001, +0.0783] |
| Devign | 149 − 47 | +0.0143 [+0.0073, +0.0215] | +0.0104 [+0.0000, +0.0210] | -0.0049 [-0.0322, +0.0224] |
| ReVeal | 149 − 47 | +0.0154 [+0.0062, +0.0244] | +0.0595 [+0.0363, +0.0846] | +0.0122 [-0.0243, +0.0489] |
| Devign | 47 − 34 | +0.0147 [+0.0062, +0.0230] | +0.0187 [+0.0086, +0.0287] | +0.0477 [+0.0203, +0.0741] |
| ReVeal | 47 − 34 | +0.0097 [-0.0018, +0.0214] | +0.0501 [+0.0324, +0.0692] | +0.0274 [-0.0061, +0.0603] |

[Archived estimates, LAVE/PQVE](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/evaluating/results/pen10/benchmark.json) · [149/47/34](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen10/benchmark.json).

## Appendix F. E1 subsets

**Table F-S1. Pairs whose two functions both have a code property graph (1,048 functions, 524 pairs, 514 commits).** Same models, cutoffs and bootstrap as Table F. *Source:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `complete_cpg`.

| Model or contrast | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0.0820 [0.0542, 0.1119] | 0.5603 [0.5500, 0.5717] | 0.5587 [0.5483, 0.5748] | 0.0630 [0.0423, 0.0846] | 0.7281 [0.6897, 0.7662] |
| LAVE45 | 0.0916 [0.0639, 0.1218] | 0.5701 [0.5580, 0.5833] | 0.5677 [0.5550, 0.5846] | 0.1031 [0.0776, 0.1300] | 0.6851 [0.6449, 0.7243] |
| LAVE147 | 0.0779 [0.0427, 0.1132] | 0.5746 [0.5568, 0.5934] | 0.5674 [0.5497, 0.5902] | 0.1145 [0.0878, 0.1412] | 0.6412 [0.6004, 0.6825] |
| LAVE147 − PQVE34 | −0.0041 [−0.0479, +0.0399] | +0.0144 [−0.0015, +0.0301] | +0.0087 [−0.0098, +0.0276] | +0.0515 [+0.0172, +0.0840] | −0.0868 [−0.1348, −0.0392] |
| LAVE147 − LAVE45 | −0.0136 [−0.0524, +0.0230] | +0.0045 [−0.0099, +0.0189] | −0.0003 [−0.0184, +0.0183] | +0.0115 [−0.0172, +0.0398] | −0.0439 [−0.0894, +0.0038] |
| LAVE45 − PQVE34 | +0.0095 [−0.0308, +0.0498] | +0.0098 [+0.0037, +0.0157] | +0.0090 [+0.0026, +0.0147] | +0.0401 [+0.0076, +0.0731] | −0.0429 [−0.0802, −0.0057] |

**Table F-S2. Pairs without a function flagged as a near duplicate of training code (1,030 functions, 515 pairs, 503 commits).** *Source:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `no_near_train`.

| Model or contrast | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0.0849 [0.0571, 0.1134] | 0.5607 [0.5505, 0.5725] | 0.5611 [0.5501, 0.5776] | 0.0660 [0.0450, 0.0874] | 0.7262 [0.6867, 0.7645] |
| LAVE45 | 0.0933 [0.0650, 0.1229] | 0.5689 [0.5569, 0.5822] | 0.5685 [0.5555, 0.5862] | 0.1029 [0.0774, 0.1305] | 0.6913 [0.6507, 0.7323] |
| LAVE147 | 0.0644 [0.0294, 0.0986] | 0.5669 [0.5492, 0.5849] | 0.5574 [0.5391, 0.5816] | 0.1029 [0.0778, 0.1292] | 0.6369 [0.5961, 0.6777] |
| LAVE147 − PQVE34 | −0.0205 [−0.0638, +0.0222] | +0.0062 [−0.0090, +0.0212] | −0.0038 [−0.0230, +0.0158] | +0.0369 [+0.0039, +0.0699] | −0.0893 [−0.1381, −0.0405] |
| LAVE147 − LAVE45 | −0.0288 [−0.0661, +0.0073] | −0.0020 [−0.0164, +0.0112] | −0.0112 [−0.0292, +0.0073] | +0.0000 [−0.0289, +0.0289] | −0.0544 [−0.1010, −0.0078] |
| LAVE45 − PQVE34 | +0.0083 [−0.0315, +0.0500] | +0.0081 [+0.0022, +0.0143] | +0.0074 [+0.0007, +0.0137] | +0.0369 [+0.0039, +0.0720] | −0.0350 [−0.0716, +0.0000] |

## Appendix G. Provenance of the reported numbers

| Results | Location (repository, commit) |
|---|---|
| Tables A–D, Appendix A–C, first study | GRACE-summary, commit bc4b745: `Runs-management/analysis_pa1_20261111/full_tables/`; SUP-LR refit in `reproduction/donor_sup_tol1e8_20261207/` |
| Table E and E-S | LAVE repository, commit 536427e: `evaluating/results/` and `LAVE_Ablations/results/` |
| Table F, F-S1, F-S2 | LAVE repository, commit 05fc14f: `docs/osf/e1_test_results_20261211/metrics.csv` |
| E1 sensitivity analyses | LAVE repository, commit 0c71f82: `docs/osf/e1_sensitivity_20261213/` |
| Bridge 14 versus 8 calls | LAVE repository, commit 243fde2: `docs/osf/bridge_14v8_20261213/exact_frozen8/` |
| Tables G and H | LAVE repository, commit 7a6e541 (E2a, E2b) and 243fde2 (corrected E2c): `docs/osf/e2_test_results_20261213/`, `docs/osf/e2c_sup_correction_20261213/exact_frozen8/` |
| Section 4.10, Tables I–K | LAVE repository, commit 5566fa1: `docs/osf/cpu_analyses_20261214/` (rules in `RULES.md`; steps 1–10 in subfolders) |
| Reproduction package for Section 4.10 | Same folder, `step10_kt/`: per-function scores under anonymous IDs, a join table to the original IDs, and a script that rebuilds the pair-state, per-step, project and label-flip tables from a clean clone with zero difference |

Labels are not stored in the public score files; the rebuild script recovers them from the published PrimeVul, Devign and ReVeal splits.
