# When Do Retrieved Examples Improve Vulnerability Ranking? A Diagnostic Replication of GRACE

## Abstract

Program graphs and retrieved examples can change a language model's predictions without improving its ability to rank vulnerable functions. We examined these effects in a diagnostic replication of GRACE and evaluated LAVE, a classifier combining prompt scores with supervised features. We compared Qwen and Gemma configurations on the same 2,732 Devign and 2,274 ReVeal functions. Some Qwen test results were known before the first registration. In an exploratory comparison, adding a labeled example to a graph-augmented prompt changed AUROC more for Gemma than for Qwen. The between-configuration differences in AUROC change were 0.0332 (95% CI 0.0158 to 0.0508) on Devign and 0.0549 (0.0283 to 0.0817) on ReVeal. The configurations also differed in system instructions and inference software. Flipping example labels revealed different response patterns, even when classifications stayed unchanged. In a preregistered evaluation on 553 PrimeVul pairs, the MCC difference between eight-call LAVE and a supervised baseline was −0.0047 (−0.0478 to 0.0376). LAVE classified both functions correctly more often but ranked the vulnerable function first less often. The ranking gap varied with the direction of the length change. Tests with Gemma also left the MCC benefit unresolved. These findings separate sensitivity to examples from ranking gains and incremental classification value.

**Keywords:** software vulnerability detection, diagnostic replication, preregistration, in-context learning, program graphs, PrimeVul, prompt sensitivity

## 1. Introduction

[GRACE](https://doi.org/10.1016/j.jss.2024.112031) classifies functions by giving a language model the source code, a textual representation of the program graph, and similar labeled examples. Lu et al. report gains with GPT-4 on Devign (FFmpeg+Qemu), ReVeal and Big-Vul. A prompt component can, however, change many predictions without improving how well the scores rank vulnerable functions, for example by moving scores across a cutoff in both directions. This paper asks two linked questions. When does adding context to the prompt improve ranking? And when the model's score is informative, does it add anything to a classifier that already uses the source code?

We start from a source-only prompt, add the target's program graph, and then add one retrieved labeled example. We vary the graph, the example code and the example label in separate comparisons, and we repeat identical prompts to measure run-to-run change. We run these prompts with two open-weight model configurations on the same functions, and we compare the resulting scores with supervised classifiers trained on the benchmark labels.

The paper makes four contributions. We trace the effect of adding a program graph and a retrieved example on matched functions across two configurations. We distinguish changes in continuous scores from changes in classifications under a label flip. We evaluate whether combining prompt scores with supervised features yields additional classification value in a registered extension. Finally, we examine how patch length and threshold-dependent decisions affect the interpretation of paired evaluations.

**Status of each result.** The work consists of two registered studies and analyses added afterwards. We label every result as one of three kinds. *Registered* results are contrasts with a decision rule fixed in a registration: the first study ([OSF hpwyc](https://osf.io/hpwyc/)), with the exposure caveats of Section 3.5, and the extension ([OSF 5fb7r](https://osf.io/5fb7r)), Sections 4.3 and 4.4. *Registered descriptive* results were named in a registration as secondary or sensitivity analyses without a decision rule. *Post hoc* results were specified after the corresponding test results were known; Section 4.6 and Appendices B to E are post hoc. For each result we also state which of its test data we had seen before. Technical decisions fixed after test data had been seen, such as recomputed thresholds, renderer and donor corrections and refits, are listed with their consequences in the table of Section 3.5 and in the timeline of Table 1.

## 2. Background and related work

Graph-based detectors such as [Devign](https://arxiv.org/abs/1909.03496) and [ReVeal](https://arxiv.org/abs/2009.07235) learn from program structure. [GRACE](https://doi.org/10.1016/j.jss.2024.112031) instead gives a language model a textual graph and retrieves examples by similarity. [Kaniewski et al.](https://arxiv.org/abs/2609.37669) reproduced several retrieval-augmented detectors and ran GRACE on 5,480 PrimeVul pairs with open-weight backbones, scoring pairs by pairwise accuracy and F1. [Stoltman et al.](https://arxiv.org/abs/2606.25356) compared program representations in prompts on 107 PrimeVul-derived cases and found graph-only prompts ahead of source-plus-graph prompts; they used accuracy on valid answers, whereas we add the graph to the source, as GRACE does, and measure AUROC over all scores.

Work on in-context learning has asked whether demonstration labels matter. [Min et al.](https://aclanthology.org/2022.emnlp-main.759/) found that random labels barely changed accuracy on many classification tasks, whereas [Wei et al.](https://arxiv.org/abs/2303.03846) found that larger models can follow flipped labels against their prior knowledge. Neither study covered vulnerability detection, and both measured how decisions change. We flip only the label of the retrieved example, keep its code fixed, and record both the direction in which each score moves and whether the decision crosses a locked cutoff, next to a repeated run of the identical prompt.

Two studies bear on how paired benchmarks are scored. [Cichoń and Dmitruk](https://arxiv.org/abs/2609.32890) showed that function-level scores track how often a model flags code more than they track pair-level correctness; we therefore report the positive prediction rate and the four pair states next to MCC. [Bian et al.](https://arxiv.org/abs/2611.24489) reported that detectors on PrimeVul often score a fix above its vulnerable version and traced this mainly to function length; we therefore split pair-rank by the direction of the length difference within each pair. [Ding et al.](https://arxiv.org/abs/2403.18624) document label noise and overlap across benchmark splits, which motivates our overlap filter.

What this study adds to these lines of work is a same-function design. The same prompts, retrieved examples and test functions are scored by two configurations, so that each prompt step can be compared between them function by function, and the resulting scores are then tested against a classifier that already uses the source code.

## 3. Methods

### 3.1 Data and splits

We use the official Devign and ReVeal splits and treat vulnerability as the positive class. Validation contains 2,732 Devign and 2,273 ReVeal functions. Test contains 2,732 Devign functions (1,255 labeled vulnerable) and 2,274 ReVeal functions (230 labeled vulnerable).

We build the retrieval banks from training data. We remove exact matches to held-out functions, keep one representative per group of duplicates with consistent labels, and discard groups with conflicting labels. The cleaned banks contain 21,691 Devign and 17,636 ReVeal examples. For the overlap analysis (Appendix A), we also exclude test functions that match training code exactly or at a token 3-gram Jaccard similarity of 0.90 or higher, leaving 2,472 Devign and 1,978 ReVeal test functions. The PrimeVul data of the extension are described in Section 3.6.

### 3.2 Prompts, arms and model configurations

The prompt places the target code first, then the graph and example blocks, and ends with a slot for the binary answer. We cap target code at 3,000 tokens and each of the other two blocks at 1,500 tokens, within an 8,192-token context. We serialize graph context from a Joern code property graph; B1 takes at most the first 40 nodes and 80 edges. For retrieval, we use CodeT5 representations and rerank candidates by lexical and syntactic similarity. When an example includes a label, it comes from the training bank. The target label never enters the prompt.

| Arm | Prompt change or control |
|---|---|
| B0 | Target source and task instruction (zero-shot reference). |
| B1 | B0 with serialized graph context. |
| B1-shuf | B1 with the graph of another function matched within ±10% in node count. |
| B1-full | Graph serialization that fills the graph budget (renderer history in Section 3.5). |
| B2 | B1 with one retrieved example and its training label. |
| B2-rand | B1 with a randomly selected example (seed 42) and its training label. |
| B2-nolabel | B2 with the example label removed. |
| B2-labelonly | B2 with the example code removed and its label retained. |
| B2-flip | B2 with the example label inverted. |
| B2-rep | Repeat of B2 with the same prompt, run as a separate inference pass. |

![Prompt arms and controls](figures/protocol_en.png)

*Protocol schematic. The main sequence adds one prompt component at each step.*

**Qwen configuration.** The first study uses Qwen3-Coder-30B-A3B-Instruct with Q4_K_M GGUF quantization, run with `llama-cpp-python` 0.3.16 and greedy decoding. At the first output position, we take logits `z₀` and `z₁` for the two label tokens and compute `s = exp(z₁) / (exp(z₀) + exp(z₁))`. We record raw response formatting and score validity separately.

**Gemma configuration.** The extension runs [Gemma-4-26B-A4B-it](https://huggingface.co/google/gemma-4-26B-A4B-it) (Q4_K_M GGUF) on a newer native llama.cpp scorer, with digits 0 and 1 as single tokens, thinking disabled, and an additional system instruction. In every arm and for every test function, the two configurations received the same user content: identical prompt text, retrieved example and truncation, with matching hashes. The configurations therefore differ in model weights, tokenizer and chat template, system instruction and runtime together, and we do not attribute a difference between them to any one of these factors.

**Input checks.** Before writing this version we checked the B2 and B2-flip inputs on all 5,006 test functions. In every case the label sentence of B2 matched the source label of the retrieved example in the training bank, B2-flip carried the inverted label, and the example code and remaining prompt text were identical between the two arms. A stratified sample of 138 functions (50 per dataset drawn by hash, plus the 38 Devign test functions whose example changed in the correction described in Section 3.5) was additionally matched to the scored prompt hashes; ten rows were read by hand. No discrepancy was found. Among the original example labels, 1,468 of the Devign and 2,029 of the ReVeal examples were labeled non-vulnerable.

**Repeat runs.** B2-rep was a separate inference pass in both configurations. For Qwen it ran in its own session with a dedicated cache tag, and all 5,006 records carry time stamps later than B2 with positive elapsed time. For Gemma it ran in separate shards, each with its own result database, log and model load, at a run time comparable to B2; the scorer has no response cache, although its logs do not record individual requests. The observed repeat runs returned scores identical to B2 for all 10,012 records of the two configurations.

### 3.3 Supervised baselines and the LAVE meta-model

The registered SUP-LR baseline fits logistic regression to 768-dimensional frozen CodeT5 embeddings from the full training split (solver tolerance 10⁻⁴); a refit on the cleaned retrieval bank with tolerance 10⁻⁸ is reported next to it (Section 3.5). SUP-MLP uses the same embeddings and one hidden layer of width 128, and SUP-METRIC fits logistic regression to 26 static code metrics. Each fit selects its cutoff on validation. We report seed 42 and retain seeds 43 and 44 in the artifacts. ALL-0 and ALL-1 predict the same class for every function.

PQVE34 is a logistic regression on 34 baseline features available before the model is queried: eight outputs of the supervised components and the 26 static metrics. LAVE adds the prompt scores. With ℓ(s) = log(s / (1 − s)) and scores clipped to [10⁻⁶, 1 − 10⁻⁶], LAVE adds three signals derived from B2: ℓ(s_B2), ℓ(s_B2) − ℓ(s_B2-flip) and ℓ(s_B2) − ℓ(s_B2-nolabel). It also adds the 34 × 3 = 102 products of the baseline features with these signals. The baseline block, the score block and the signal block are each standardized on the training rows of a fit (each training fold during model selection, the full validation set for the final model); the products are formed from the standardized values and standardized again on the same rows.

Two score sets exist. The development configuration uses 14 calls per function and 10 score columns: eight single-call arms (B0, B1, B1-full, B2, B2-flip, B2-labelonly, B2-nolabel and B3) and the means of B1-shuf and B2-rand over seeds 42 to 44. This gives 47 columns before and 149 after the interactions (LAVE149 and LAVE47). The registered configuration uses eight calls and eight score columns (B0, B1, B1-full, B2, B2-flip, B2-labelonly, B2-nolabel and B2-rand with seed 42), giving LAVE45 and LAVE147. Each model selects its L2 penalty C by grouped three-fold out-of-fold average precision on validation from the grid {0.001, 0.01, 0.05, 0.1, 1}, where C = 0.001 is the strongest penalty; it then selects an MCC cutoff on the out-of-fold scores. The primary penalty is uniform across coefficients; a sensitivity setting weights the interaction coefficients ten times more heavily.

In the first study, the paired meta-models P_pre and P_post share the 34 baseline features and three stratified group folds; P_post adds the B2 score, a validity indicator and interactions with the baseline prediction. Both use the P_pre decision when the LLM score is invalid. The registered routing analysis, in which a classifier decides before querying which functions to send to the model, is summarized in Section 4.5 and detailed in Appendix C.

### 3.4 Metrics and inference

We compute AUROC from continuous scores and average precision (AP) from the same scores, and report MCC, balanced accuracy, F1 and the positive prediction rate at stated cutoffs. On validation, we select the cutoff with the highest MCC on a grid from 0.01 to 0.99 in steps of 0.01, breaking ties toward 0.5. B2-flip and B2-rep use the B2 cutoff. For comparisons of positive prediction rates, all arms use 0.5.

We match scores by test ID and compute 95% percentile intervals with 5,000 paired cluster-bootstrap draws (seed 20261117), resampling commits on Devign (2,068 test clusters) and PrimeVul, and source-file hashes on ReVeal (646). The registered margins are 0.02 AUROC and 0.03 MCC for prompt comparisons, 0.15 MCC for SUP-LR versus B2, and 0.02 MCC for the meta-model comparisons. In the first study, two-sided McNemar tests compare paired classification errors at each MCC row's cutoffs, and Holm's method adjusts 22 tests per threshold policy: the 11 registered contrasts on each of the two datasets.

**Direction of a label flip.** Let d be the original label of the retrieved example. For each function, the directional shift is D = (1 − 2d)(s_flip − s_B2). D > 0 means that the score moved toward the new label and D < 0 that it moved away from it. A score can shift without any change in the classification at the cutoff. We count shifts of any size and, separately, changes in classification at the locked B2 cutoff.

### 3.5 First study: registration, exposure and deviations

Before registration we had inspected test MCC and AUROC for B0, B1 and B2 on both benchmarks, and the raw B2-flip labels for 230 Devign test functions, of which 225 are kept in the reported run. The test runs of every other arm, the supervised baselines, the meta-models and the routing analysis took place after registration. We therefore treat contrasts among B0, B1 and B2 as analyses of existing data and report each threshold-dependent result under both the registered and the retrospective thresholds. [OSF registration](https://osf.io/hpwyc/) · [Exposure record](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

| Item | Consequence for interpretation |
|---|---|
| B0/B1 thresholds | Full-validation recomputation took place after test exposure. We retain the registered values and label results using the updated values as retrospective. |
| B1-full renderer | After test exposure we corrected the test renderer, which then reproduced the graph blocks of all 5,005 validation prompts behind the cutoffs. The comparison stays descriptive. [Renderer audit](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/worklogs/2026-11-12_bao_cao_metric_cac_arm_hoan_tat.md#L405) |
| B2-rand ReVeal, seeds 42/43 | Each run combines two runtime contracts. Seed 44 used one contract and gave the same conclusion at the AUROC margin. |
| B2 scores in the meta-models | A donor correction changed the retrieved example for 28 Devign validation and 38 Devign test functions. We reran the meta-model and routing analysis with the corrected B2 scores; Devign estimates changed in the third decimal and no verdict changed. [Change log](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/CHANGES_AFTER_PREREG.md) |
| SUP-LR training set | After test exposure we refitted SUP-LR on the cleaned retrieval bank with tolerance 10⁻⁸ (cutoffs Devign 0.36, ReVeal 0.15). SUP-LR − B2 MCC moved from 0.1593 to 0.1534 on Devign and from 0.1939 to 0.1771 on ReVeal; of the four combinations of training set and tolerance, only the cleaned bank with tolerance 10⁻⁴ puts the Devign estimate below the 0.15 margin (0.1425). [Refit](https://github.com/kazunguyen/GRACE-summary/tree/docs/phase1-consolidation-20261125/reproduction/donor_sup_tol1e8_20261207) |
| Runtime provenance | For the B2-nolabel, B2-labelonly and B2-rep test processes, records, model, scores and process logs match, but evidence for GPU layer placement is incomplete. [Runtime audit](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/Runs-management/runtime_session_reconciliation_20261110/REPORT.md#L9) |

A reproduction package rebuilds Tables 2 and 3, the label-sensitivity counts of Section 4.2 and the post-query comparison of Section 4.5 from the stored scores; on 16 December 2026 it reproduced all of them exactly.

### 3.6 Registered extension: PrimeVul and a second configuration

After the analyses above, we registered a second study before running it ([OSF 5fb7r](https://osf.io/5fb7r), DOI 10.17605/OSF.IO/5FB7R, public on 10 December 2026, 11:30 UTC). It has two parts.

**E1 (PrimeVul, Qwen).** E1 asks whether the meta-model adds information on data that played no role in its development. We use the paired functions of [PrimeVul](https://arxiv.org/abs/2403.18624): each pair holds a vulnerable function and its patched version. We removed pairs whose two functions are identical after token normalization, pairs in which either function overlaps Devign or ReVeal (exact match or token 3-gram Jaccard ≥ 0.90), and pairs that duplicate an earlier evaluation pair. The test split then has 1,106 functions in 553 pairs from 541 commits, and validation 1,102 functions in 551 pairs. The supervised components and the retrieval bank use a cleaned PrimeVul training split of 8,627 functions. Qwen scores the eight registered prompts per function on the original runtime. The primary quantity is ΔMCC = MCC(LAVE147) − MCC(PQVE34) at each model's own cutoff, with a 95% interval [L, U] and point estimate d. The registered decision order is: U < 0, harm; otherwise U < 0.02, a gain of 0.02 is ruled out; otherwise L > 0 and d ≥ 0.02, benefit; otherwise inconclusive. AUROC, AP, pair-correct (both functions of a pair classified correctly), pair-rank (the vulnerable function scored above its patch, ties counting one half), the contrasts 147 − 45 and 45 − 34, and two subsets are registered descriptive analyses.

Joern produced no usable graph for 56 of the 1,106 test functions (48 errors reported by Joern, 8 graphs rejected by the quality filter); all 56 prompts use the renderer's missing-graph path, and Appendix F reports the complete-graph subset. Joern numbers graph nodes per processing batch, so all PrimeVul prompts use node IDs renumbered within each function; a check on training data before any model call confirmed that this makes prompts independent of batch position.

**E2 (Devign and ReVeal, Gemma).** E2 repeats three diagnostics with the Gemma configuration on the same Devign and ReVeal test functions and retrieved examples: (E2a) B2 against B0, testing jointly whether ΔAUROC < 0.02 and ΔMCC < 0.03; (E2b) the net label sensitivity, the flip change rate minus the repeat change rate at the locked B2 cutoff, against 0.15; and (E2c) LAVE147 against PQVE34, refitted on Gemma validation scores. Each comparison has a one-sided null-centred cluster-bootstrap p-value, and Holm's method adjusts the six p-values. By design, E1 used 17,664 model calls and E2 85,094. A pre-run check that replayed 600 Qwen validation prompts on the Gemma runtime gave a Spearman correlation of 0.976 with the original scores and 95.3% agreement at the registered cutoffs, below the planned 0.99 and 98%; E1 therefore kept the original Qwen runtime. Before registration we had seen metrics from earlier Gemma-4 runs on the same test functions through a hosted API with the original GRACE prompts, so E2 is a replication under a fixed protocol rather than a test on unseen data.

**Table 1. Timeline of the registered extension (UTC).** Each step links to a commit, run log or OSF update in the LAVE repository and on OSF 5fb7r.

| Part | Step | Time | Evidence |
|---|---|---|---|
| Both | Registration public | 10 Dec 2026, 11:30 | OSF 5fb7r |
| E1 | Model weights and cutoffs committed | 11 Dec, 02:22 | commit `db3fa13` |
| E1 | Test scoring started | 11 Dec, 02:41 | run log |
| E1 | Runtime-check change filed | 11 Dec, 03:23 | OSF update |
| E1 | Test labels joined | 11 Dec, 18:53 | analysis log |
| E1 | Score hashes and result table committed together | 11 Dec, 18:54 | commit `05fc14f` |
| E2 | Gemma cutoffs, E2a/E2b lock committed | 12 Dec, 04:58 | lock commit |
| E2 | Test scoring started | 12 Dec, 04:59 | run log |
| E2 | Runtime-check change filed | 12 Dec, 08:02 | OSF update |
| E2 | E2c meta-models first locked, before the E2c-only test calls | 12 Dec, 18:25 | lock commit |
| E2 | Test score hashes committed, before labels were joined | 13 Dec, 07:13 | commit |
| E2 | Duplicate-session note filed | 13 Dec, 07:16 | OSF update |
| E2 | Error in the E2c baseline features found after the first E2 tables | 13 Dec, about 14:30 | worklog |
| E2 | Correction plan committed | 13 Dec, 15:20 | commit `777e062` |
| E2 | Corrected E2c fit committed | 13 Dec, 23:36 | commit `243fde2` |
| E2 | Correction filed as the sixth version of the registration | 14 Dec, 00:42 (approved 01:57) | OSF update |

We committed E1 weights and decision thresholds before scoring the test set. On 11 December, the analysis log records the label join at 18:53 UTC. The score hashes and results were committed together at 18:54 UTC. We therefore lack an independent, pre-join commitment to the E1 test scores. The E1 section of the registration requires testing all retained IDs once after the validation choices are locked, which this sequence meets; the requirement to lock score files before the truth is joined belongs to E2, whose score hashes were committed before its labels were joined. The order of the E1 records neither shows that the scores were fixed before the join nor indicates that labels were used in scoring.

| Item (registration 5fb7r) | Consequence for interpretation |
|---|---|
| Runtime fingerprints, E1 and E2 | The registered fingerprints included hashes that change on every compilation. Each part therefore compiled its backend once and reused it, and every session checked the remaining runtime identity before any model call. Both changes were filed before any test result. Prompts, plans, scorer, models, metrics and decision rules are unchanged. |
| Cloud sessions, E2 | Five duplicate sessions, cancelled while queued by a method that did not stop them, may have run in the background; their outputs were never downloaded or used. |
| SUP features, E2c | The E2c meta-models were first locked on baseline features whose SUP-LR columns came by mistake from the first study's fit (tolerance 10⁻⁴) instead of the registered fit (cleaned bank, tolerance 10⁻⁸). After finding the error (Table 1), we refitted both meta-models on validation only with the registered features; the selected penalty and cutoffs did not change. The corrected fit came after test labels had been joined for the first run, although it used no test information. Devign ΔMCC moved from +0.00938 to +0.00937 and the ReVeal value did not change; no decision changed. |
| E2c test calls | E2c reuses the E2a/E2b scores for the arms they share and adds its own test calls for the remaining arms. |
| Validation lock of E1 | The grouped search selected C = 0.001, the strongest penalty on the grid, for all three E1 models; out-of-fold AP was 0.5715 for PQVE34, 0.5653 for LAVE45 and 0.5506 for LAVE147, in this order at every C. A stronger penalty might have been chosen on a wider grid. |

## 4. Results

### 4.1 Replication with Qwen (first study, registered)

The full GRACE prompt did not rank vulnerable functions better than the source-only prompt. B2 − B0 ΔAUROC was −0.0100 [−0.0280, 0.0078] on Devign and −0.0079 [−0.0357, 0.0183] on ReVeal, and both intervals exclude a gain of 0.02. Under the registered thresholds, Devign's MCC interval still allows a gain of 0.03 and ReVeal's rules it out; under the retrospective thresholds both rule it out. B0 and B2 test metrics were inspected before registration, so this is an analysis of existing data. Adding the example raised the positive prediction rate at the shared cutoff of 0.5 from 46.63% to 65.08% on Devign and from 27.13% to 46.00% on ReVeal, while B2 − B1 ΔAUROC intervals contained zero.

**Table 2. Selected test metrics, seed 42.** MCC under the registered and the retrospective threshold sets, cutoff in parentheses; the sets differ only for B0 and B1. B0, B1 and B2 test metrics were inspected before registration. F1 uses the common 0.5 rule. *Source:* analysis exports `table_A_metrics.csv` in `tables_prereg/` and `tables_corrected/` at commit bc4b745; refit in `reproduction/donor_sup_tol1e8_20261207/anchor/sup_lr_table_a.json`.

| Arm | Devign AUROC | Devign AUPRC | Devign MCC registered (τ) | Devign MCC retrospective (τ) | Devign F1 @ 0.5 | ReVeal AUROC | ReVeal AUPRC | ReVeal MCC registered (τ) | ReVeal MCC retrospective (τ) | ReVeal F1 @ 0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ALL-1 | — | — | — | — | 0.6295 | — | — | — | — | 0.1837 |
| B0 | 0.5405 | 0.5153 | 0.0292 (0.08) | 0.0922 (0.98) | 0.5042 | 0.5740 | 0.1260 | 0.0856 (0.44) | 0.0874 (0.30) | 0.2019 |
| B1 | 0.5335 | 0.5023 | 0.0641 (0.88) | 0.0788 (0.98) | 0.4943 | 0.5841 | 0.1238 | 0.0532 (0.74) | 0.0523 (0.63) | 0.1795 |
| B2 | 0.5305 | 0.4856 | 0.0597 (0.70) | 0.0597 (0.70) | 0.5592 | 0.5662 | 0.1221 | 0.0645 (0.12) | 0.0645 (0.12) | 0.1959 |
| SUP-LR, registered fit | 0.6559 | 0.6321 | 0.2190 (0.37) | 0.2190 (0.37) | 0.5434 | 0.7709 | 0.2841 | 0.2584 (0.15) | 0.2584 (0.15) | 0.2323 |
| SUP-LR, refit | 0.6566 | 0.6335 | 0.2131 (0.36) | 0.2131 (0.36) | 0.5414 | 0.7435 | 0.2657 | 0.2415 (0.15) | 0.2415 (0.15) | 0.2364 |

**Table 3. Registered paired contrasts of the first study.** Δ is the first arm minus the second, with 95% paired cluster-bootstrap intervals and the verdict at margin δ. MCC rows show raw two-sided McNemar p and Holm-adjusted p over 22 tests within each threshold policy. "Locked" is each arm's validation cutoff applied unchanged on test. *Source:* [`contrasts.csv`](https://github.com/kazunguyen/GRACE-summary/blob/bc4b745/Runs-management/analysis_pa1_20261111/full_tables/contrasts.csv) at commit bc4b745 (partition `full`, seed 42); refit rows from `reproduction/donor_sup_tol1e8_20261207/pa1_donor_sup_tol1e8/contrasts.csv`.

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

For Qwen, a random example ranked as well as the retrieved one (B2 − B2-rand intervals below 0.02 on both datasets; seed 44 on ReVeal, under one runtime contract, gave −0.0087 [−0.0304, 0.0142]), and removing the example label left ranking unchanged. B2-labelonly exceeded B1 by 0.0128 and 0.0165 AUROC, both below 0.02. Because B2 − B1 was itself negative (−0.0030 [−0.0186, 0.0122] and −0.0179 [−0.0400, 0.0041]), the registered criterion that B2-labelonly recover 80% of the B1-to-B2 gain cannot be interpreted. Adding the graph ruled out a 0.02 gain on Devign only, and B1-full reached AUROC 0.5311 and 0.5782 against 0.5335 and 0.5841 for B1 (descriptive, Section 3.5). B2 reached F1 0.5592 on Devign at 0.5, below the always-vulnerable baseline (0.6295); Lu et al. report 0.6511 on FFmpeg+Qemu and 0.4313 on ReVeal with a different model and sample.

![Devign ROC curves](figures/fig_roc_devign.png)
![ReVeal ROC curves](figures/fig_roc_reveal.png)

*Figure 1. ROC curves for selected prompt arms and the supervised baseline on each official test set. The diagonal marks chance ranking.*

### 4.2 Label sensitivity with Qwen (first study, registered)

At the locked B2 cutoffs, flipping the example label changed 554 of 2,732 Devign and 243 of 2,274 ReVeal predictions, and repeating B2 changed none of the 5,006 predictions. The net sensitivities were 20.28 percentage points [18.75, 21.76] on Devign and 10.69 [9.15, 12.25] on ReVeal; Devign's interval lies above the registered 15-point threshold and ReVeal's below it. These counts are changes at the cutoff of 0.70 (Devign) and 0.12 (ReVeal) from the registered analysis record (`sensitivity.csv`, mode `locked_B2`); the analysis code's own table at the common 0.5 cutoff gives different counts. Of the 2,732 Devign B2-flip predictions, 225 come from a run whose raw labels we viewed before registration.

### 4.3 Second configuration: Gemma on Devign and ReVeal (E2, registered)

All 85,094 Gemma calls returned a digit with finite logits. Validation cutoffs were 0.03 (B0) and 0.97 (B2) on Devign and 0.99 and 0.61 on ReVeal; the refitted meta-models used 0.45 (LAVE147) and 0.46 (PQVE34) on Devign and 0.16 for both on ReVeal.

**Registered decisions.** Table 4 lists the six registered contrasts. None met its decision rule, and every Holm-adjusted p-value equals 1. For E2a, the tested hypothesis was that both ΔAUROC < 0.02 and ΔMCC < 0.03; a Holm p-value of 1 means that this hypothesis of no meaningful gain was not supported, which is consistent with the observed AUROC increase. For E2b, the net sensitivity lay above zero but below the registered threshold of 15 points. For E2c, both intervals contain zero and 0.02.

**Table 4. Registered E2 contrasts.** E2a combines its two one-sided p-values by their maximum, so both rows share one p-value. Net flip − repeat is in percentage points. Holm adjusts the six comparisons. *Source:* [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/7a6e541/docs/osf/e2_test_results_20261213/table_E2.csv) for E2a and E2b; [`table_E2.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/table_E2.csv) of the corrected fit for E2c.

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

**Descriptive estimates.** Unlike Qwen, Gemma ranked vulnerable functions better with the full prompt than with the source-only prompt: ΔAUROC was +0.0226 [0.0101, 0.0349] on Devign and +0.0487 [0.0245, 0.0728] on ReVeal, and the ReVeal interval lies entirely above 0.02. ΔMCC intervals contained zero. Flipping only the example label changed 9.22% of Devign and 12.53% of ReVeal predictions, and the repeated prompt changed none. With the flipped label, AUROC fell to 0.5447 and 0.5393. The E2c values come from the corrected fit (Section 3.6); the first run gave +0.0094 [−0.0163, 0.0349] on Devign and the same ReVeal value. The E2c AUROC differences were −0.0035 [−0.0120, 0.0051] and +0.0110 [−0.0066, 0.0321]. Table 5 gives the per-arm AUROC, which is not part of the registered family.

**Table 5. Descriptive Gemma test metrics.** 95% cluster-bootstrap percentiles (5,000 draws), not adjusted. B2-rep reproduces B2 exactly. *Source:* [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/c33414c/docs/osf/e2_test_results_20261213/descriptive/e2_descriptive_test.csv) for the prompt arms; [`e2_descriptive_test.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/e2c_sup_correction_20261213/exact_frozen8/e2_descriptive_test.csv) of the corrected fit for the meta-models.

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
| MCC PQVE34 | 0.2820 [0.2390, 0.3242] | 0.3368 [0.2740, 0.3974] |
| MCC LAVE147 | 0.2913 [0.2468, 0.3355] | 0.3245 [0.2578, 0.3873] |

### 4.4 PrimeVul with Qwen (E1, registered)

All 8,848 test calls returned finite scores. Validation selected C = 0.001 for all three models and cutoffs of 0.53 (PQVE34), 0.49 (LAVE45) and 0.48 (LAVE147).

LAVE147 reached an MCC of 0.0755 and PQVE34 one of 0.0802, a difference of −0.0047 [−0.0478, 0.0376]. The interval contains zero and extends above 0.02, so the registered rule classifies the result as inconclusive: the data neither show the specified gain of 0.02 nor rule it out, and they also allow a loss of about the same size. The half-width of the interval, 0.0427, is more than twice the margin. We do not conclude that the two models are equivalent. All three models ranked functions only slightly better than chance (AUROC 0.560 to 0.574). Adding the eight scores to PQVE34 (LAVE45 − PQVE34) raised AUROC by 0.0096 [0.0035, 0.0156] and AP by 0.0086 [0.0022, 0.0146], a registered descriptive estimate without a clear MCC change. Adding the 102 interactions (147 − 45) produced no MCC, AUROC or AP difference whose interval excluded zero.

At the pair level, LAVE147 classified both functions of a pair correctly in 11.0% of pairs against 6.1% for PQVE34 (+4.9 points [1.6, 8.1]), but scored the vulnerable function above its patch in 64.6% of pairs against 73.2% (−8.6 points [−13.3, −4.2]). This ranking gap is concentrated in the 455 pairs whose patch is longer than the vulnerable function (−0.114 [−0.164, −0.064]); with the two length directions weighted equally the gap is −0.0117 [−0.0796, 0.0553] (Section 4.6). Pair-correct depends on how many functions a model flags: PQVE34 predicted 15.4% of test functions as vulnerable, LAVE147 67.9%. The complete-graph subset gave ΔMCC −0.0041 [−0.0479, 0.0399], and the subset without near duplicates of training code −0.0205 [−0.0638, 0.0222] (Appendix F). Two registered sensitivity analyses also left zero and 0.02 inside their MCC intervals: a tenfold interaction penalty gave +0.0254 [−0.0135, 0.0637], and applying PQVE34's cutoff to all models gave +0.0113 [−0.0296, 0.0528] ([source](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/0c71f82/docs/osf/e1_sensitivity_20261213/e1_sensitivity_metrics.csv)).

**Table 6. E1 on the PrimeVul test split (1,106 functions, 553 pairs, 541 commits).** Each model uses its own validation cutoff for MCC and pair-correct; pair-rank counts ties as one half. Only the LAVE147 − PQVE34 MCC row is the registered primary outcome; the other intervals are descriptive. *Source:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `all`.

| Model or contrast | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0.0802 [0.0532, 0.1092] | 0.5596 [0.5497, 0.5709] | 0.5588 [0.5485, 0.5741] | 0.0615 [0.0417, 0.0826] | 0.7315 [0.6956, 0.7676] |
| LAVE45 | 0.0961 [0.0692, 0.1257] | 0.5692 [0.5578, 0.5822] | 0.5675 [0.5549, 0.5844] | 0.1067 [0.0820, 0.1341] | 0.6926 [0.6545, 0.7315] |
| LAVE147 | 0.0755 [0.0417, 0.1093] | 0.5741 [0.5565, 0.5920] | 0.5640 [0.5464, 0.5872] | 0.1103 [0.0848, 0.1369] | 0.6456 [0.6047, 0.6853] |
| LAVE147 − PQVE34 | −0.0047 [−0.0478, +0.0376] | +0.0145 [−0.0013, +0.0295] | +0.0052 [−0.0137, +0.0246] | +0.0488 [+0.0164, +0.0806] | −0.0859 [−0.1325, −0.0415] |
| LAVE147 − LAVE45 | −0.0206 [−0.0579, +0.0169] | +0.0049 [−0.0093, +0.0185] | −0.0035 [−0.0210, +0.0158] | +0.0036 [−0.0251, +0.0325] | −0.0470 [−0.0909, −0.0036] |
| LAVE45 − PQVE34 | +0.0159 [−0.0235, +0.0553] | +0.0096 [+0.0035, +0.0156] | +0.0086 [+0.0022, +0.0146] | +0.0452 [+0.0127, +0.0785] | −0.0389 [−0.0744, −0.0036] |

**Relation to the development results.** On the Devign and ReVeal test sets used during development, the 14-call LAVE149 had exceeded PQVE34 by +0.0613 [0.0275, 0.0941] and +0.0701 [0.0227, 0.1174] MCC (post hoc, Appendix E). On the two development benchmarks, the eight-call Qwen variant retained an MCC advantage over PQVE34 (+0.0612 [0.0278, 0.0942] and +0.0696 [0.0196, 0.1170]), with ΔMCC (14 − 8 calls) of −0.0013 [−0.0120, 0.0084] and +0.0041 [0.0000, 0.0092] ([source](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/243fde2/docs/osf/bridge_14v8_20261213/exact_frozen8/bridge_14v8_test.csv)). This result does not establish whether the effect of reducing the number of calls differs on PrimeVul or with Gemma. Across the registered tests (E1 on PrimeVul with Qwen, E2c on Devign and ReVeal with Gemma), an MCC benefit of LAVE has not been confirmed.

### 4.5 Supervised baselines and post-query value (first study, registered)

SUP-LR exceeded B2 by 0.1593 MCC [0.0952, 0.2267] on Devign and 0.1939 [0.1136, 0.2714] on ReVeal under the registered fit, and by 0.1534 [0.0891, 0.2206] and 0.1771 [0.1048, 0.2493] after the refit. The estimates sit close to the 0.15 margin: across the four SUP-LR fits in the reproduction package, the Devign estimate ranges from 0.1425 to 0.1593. SUP-LR reached AUROC 0.6559 and 0.7709 (registered fit), so only ReVeal met the separate AUROC criterion of 0.68.

Adding the B2 score to the supervised meta-model did not reach an MCC gain of 0.02 at a shared cutoff. With the cutoff selected on P_pre validation predictions (0.53 and 0.20), P_post − P_pre ΔMCC was −0.0016 [−0.0107, 0.0075] on Devign and −0.0078 [−0.0169, −0.0010] on ReVeal, and ΔAUROC was −0.0015 [−0.0040, 0.0012] and −0.0004 [−0.0017, 0.0009]. With separate cutoffs, the ReVeal interval reached 0.0260 and still allowed a 0.02 gain.

Relative to the supervised default decision, B2 repaired 400 Devign and 164 ReVeal errors while introducing 716 and 875; neither repair count exceeded the registered 95th percentile of a random expert with the same positive rate (464.0 and 173.3). At a 10% query budget, a router trained to predict where the model helps changed balanced accuracy relative to random routing by +0.0195 [0.0129, 0.0262] on Devign and −0.0487 [−0.0748, −0.0249] on ReVeal; only ReVeal met the registered criterion for ruling out a routing benefit (Appendix C). In a 30-case blind pilot review, both raters preferred the retrieved example over a random one in every case (Cohen's κ = 1.00), mostly citing shared function families, APIs or modules; mechanism-level relevance is left for a larger review.

### 4.6 Post hoc analyses: where the configurations differ

The analyses in this section were specified in a rules file committed before each of them read test labels, but after the registered E1 and E2 results were known. Tables 7 to 10 combine the analyses of 14 December 2026 with additional analyses run on 16 December 2026. They are post hoc and descriptive, and none changes a registered estimate, interval or decision. Intervals are 95% cluster-bootstrap percentiles (5,000 draws, seed 20261117), not adjusted for multiplicity. Every Gemma − Qwen difference combines the model, the system instruction and the runtime (Section 3.2).

**Which prompt step changes ranking.** Table 7 splits the full-prompt difference into the graph step and the example step for both configurations, on the same functions with the same user content. The configurations differ at the example step and not at the graph step. Within the Gemma configuration, adding the example raised AUROC by 0.0302 and 0.0370, whereas for Qwen it changed AUROC by −0.0030 and −0.0179. A direct comparison of the two steps, the example-step difference minus the graph-step difference, gave +0.0339 [0.0107, 0.0580] on Devign and +0.0533 [0.0178, 0.0880] on ReVeal.

**Table 7. ΔAUROC by prompt step on Devign and ReVeal test.** The last row of each dataset compares the two steps on the same bootstrap draws. *Source:* `docs/osf/cpu_analyses_20261214/` (step 2) and the 16 December analysis (table 05).

| Dataset | Step | Qwen | Gemma | Gemma − Qwen |
|---|---|---:|---:|---:|
| Devign | Graph (B1 − B0) | −0.0070 [−0.0197, 0.0057] | −0.0076 [−0.0159, 0.0005] | −0.0006 [−0.0149, 0.0137] |
| Devign | Example (B2 − B1) | −0.0030 [−0.0186, 0.0122] | +0.0302 [0.0210, 0.0399] | +0.0332 [0.0158, 0.0508] |
| Devign | Full (B2 − B0) | −0.0100 [−0.0280, 0.0078] | +0.0226 [0.0101, 0.0349] | +0.0326 [0.0115, 0.0535] |
| Devign | Example step − graph step | — | — | +0.0339 [0.0107, 0.0580] |
| ReVeal | Graph (B1 − B0) | +0.0101 [−0.0092, 0.0287] | +0.0117 [−0.0035, 0.0264] | +0.0016 [−0.0171, 0.0201] |
| ReVeal | Example (B2 − B1) | −0.0179 [−0.0400, 0.0041] | +0.0370 [0.0186, 0.0560] | +0.0549 [0.0283, 0.0817] |
| ReVeal | Full (B2 − B0) | −0.0079 [−0.0357, 0.0183] | +0.0487 [0.0245, 0.0728] | +0.0565 [0.0265, 0.0877] |
| ReVeal | Example step − graph step | — | — | +0.0533 [0.0178, 0.0880] |

**Which part of the example matters.** Table 8 reports, for every example control, the Gemma − Qwen difference in B2 − control AUROC; we report all four controls. Within Gemma, B2 exceeded B2-rand by 0.0303 [0.0205, 0.0406] and 0.0365 [0.0184, 0.0554], B2-labelonly by 0.0185 and 0.0253, and B2-nolabel by 0.0246 and 0.0159 (ReVeal lower bound 0.0013). Within Qwen, only B2 − B2-labelonly on ReVeal excluded zero, and it was negative (−0.0344 [−0.0588, −0.0103]). B2 − B2-flip was 0.0065 [−0.0105, 0.0233] and 0.0401 [0.0155, 0.0648] for Qwen, and 0.0449 [0.0330, 0.0571] and 0.0679 [0.0416, 0.0935] for Gemma. The retrieved example's label, used directly as a score without calling the model, reached AUROC 0.5482 [0.5255, 0.5713] on Devign, 0.5465 [0.5157, 0.5787] on ReVeal and 0.5416 on PrimeVul. This label control differs from B2-labelonly, whose score is returned by the model (Qwen 0.5462, 0.6005 and 0.5300; Gemma 0.5710 and 0.5819).

**Table 8. Gemma − Qwen difference in AUROC(B2) − AUROC(control).** Same bootstrap draws for both configurations; B2-rand uses seed 42 in both.

| Control | Devign [95% CI] | ReVeal [95% CI] |
|---|---:|---:|
| B2-rand | +0.0316 [0.0132, 0.0498] | +0.0508 [0.0261, 0.0763] |
| B2-labelonly | +0.0343 [0.0164, 0.0526] | +0.0597 [0.0337, 0.0863] |
| B2-nolabel | +0.0210 [0.0067, 0.0364] | +0.0219 [−0.0011, 0.0459] |
| B2-flip | +0.0384 [0.0154, 0.0626] | +0.0278 [−0.0133, 0.0678] |

**Direction of score shifts and of decisions under a label flip.** Table 9 counts, for each configuration, the functions whose score moved toward the new label (D > 0, Section 3.4), separately by the direction of the flip, and next to it the decisions that changed at the locked cutoff. No shift was exactly zero. For Qwen, most scores moved away from the new label; for Gemma, most moved toward it. Because ReVeal has 2,029 examples labeled 0 and 245 labeled 1, the pooled share is dominated by flips from 0 to 1; the equal-weight column averages the two flip directions. The Gemma − Qwen difference in the share toward the new label was 0.5743 [0.5532, 0.5954] on Devign and 0.4714 [0.4400, 0.5043] on ReVeal (equal-weight: 0.5279 [0.4895, 0.5676]). PrimeVul has no locked cutoffs for the prompt arms and no repeat run, so its row is descriptive at 0.5.

**Table 9. Label flip: score shifts and decision changes.** Decision changes use the locked B2 cutoff (PrimeVul: 0.5). *Source:* tables 07 and 11 of the 16 December analysis; decision counts from `cpu_analyses_20261214/`.

| Dataset | Configuration | Scores toward new label | Flip 0 → 1 | Flip 1 → 0 | Equal-weight | Decisions changed | Toward / away |
|---|---|---:|---:|---:|---:|---:|---:|
| Devign | Qwen | 521 / 2,732 (19.1%) | 20.8% | 17.1% | 18.9% | 554 | 40 / 514 |
| ReVeal | Qwen | 932 / 2,274 (41.0%) | 43.1% | 23.3% | 33.2% | 243 | 56 / 187 |
| PrimeVul | Qwen | 163 / 1,106 (14.7%) | 15.3% | 14.1% | 14.7% | 174 | 7 / 167 |
| Devign | Gemma | 2,090 / 2,732 (76.5%) | 78.3% | 74.4% | 76.4% | 252 | 160 / 92 |
| ReVeal | Gemma | 2,004 / 2,274 (88.1%) | 88.7% | 83.3% | 86.0% | 285 | 259 / 26 |

The size of the shifts also differs. For Gemma, 90.74% (Devign) and 93.32% (ReVeal) of B2 scores lie outside [0.05, 0.95], and 65.41% and 62.80% of flips moved the score by less than 0.001; on the log-odds scale, which preserves the direction of a shift, the median absolute shift was 2.285 and 2.946. A locked cutoff far from 0.5 (Gemma: 0.03 and 0.97 on Devign, 0.99 and 0.61 on ReVeal) therefore changed few decisions even where scores moved consistently.

**Same-function comparison.** On the same functions, the score shifts induced by flipping the example label had opposite signs for the two configurations in 1,709 of 2,732 cases on Devign (62.55%, 95% CI 60.66 to 64.38%) and 1,226 of 2,274 on ReVeal (53.91%, 50.98 to 56.93%). These figures include small shifts; when both shifts exceeded 0.01 in absolute value, the shares were 256 of 465 and 245 of 391, but these subsets are selected on the model outputs and serve only as a sensitivity check. At the locked thresholds, both classifications changed for only 65 and 37 functions, respectively. Among these, 35 (95% CI 41.2 to 66.2%) and 28 (58.3 to 91.7%) changes were in opposite directions. This share is conditional on both decisions having changed and should not be compared with the share over all functions without regard to the denominators. None of these direction counts identifies a mechanism, and a shift toward the new label does not by itself imply a ranking gain.

**Length and pair-rank on PrimeVul.** On the validation pairs the vulnerable function was shorter than its patch in 455 of 551 pairs, so before reading test labels we fixed the rule "rank the shorter function as vulnerable", which can be applied only when both versions of the pair are known. On the test pairs this rule reached a pair-rank of 0.8517, above PQVE34 (0.7315) and LAVE147 (0.6456). Table 10 splits pair-rank by the direction of the length difference. The LAVE147 − PQVE34 gap sums to −52 pair credits in the patch-longer group, +6 in the patch-shorter group and −1.5 among equal-length pairs, −47.5 credits over 553 pairs, which is the −8.59-point gap of Table 6. When the patch was shorter, both models' intervals contained 0.5.

**Table 10. Pair-rank on PrimeVul test by length direction.** Length is the token count of the function before truncation; 60 pairs contain a function truncated at 3,000 tokens.

| Group | Pairs | PQVE34 | LAVE147 | LAVE147 − PQVE34 |
|---|---:|---:|---:|---:|
| Patch longer | 455 | 0.791 [0.754, 0.828] | 0.677 [0.635, 0.720] | −0.114 [−0.164, −0.064] |
| Patch shorter | 66 | 0.439 [0.318, 0.559] | 0.530 [0.409, 0.652] | +0.091 [−0.031, 0.215] |
| Equal length | 32 | 0.484 [0.313, 0.656] | 0.438 [0.281, 0.594] | −0.047 [−0.281, 0.188] |
| Pair with truncation | 60 | 0.658 [0.533, 0.775] | 0.650 [0.517, 0.767] | −0.008 [−0.183, 0.158] |
| No truncation | 493 | 0.740 [0.701, 0.778] | 0.645 [0.603, 0.688] | −0.095 [−0.142, −0.047] |

A sensitivity analysis of sample composition reweights the two unequal-length groups. On the 521 unequal-length pairs, the gap was −0.0883 [−0.1355, −0.0421]; weighting the patch-longer and patch-shorter groups equally gave −0.0117 [−0.0796, 0.0553] (PQVE34 0.6153, LAVE147 0.6036; the length rule scores 0.5 by construction). The reweighting moved the gap by +0.0766 [0.0264, 0.1276], and the gap in the patch-longer group minus the gap in the patch-shorter group was −0.2052 [−0.3377, −0.0705]. At the function level, negative length alone ranked functions at AUROC 0.516. This comparison shows that the pair-rank gap depends on the length composition of the sample; it does not remove every length effect and does not show that the models rely on length. In 442 of 553 pairs (79.9%) both functions fell on the same side of the cutoff for both models; within these pairs, a descriptive subset that depends on the model outputs, the gap was −0.0690 [−0.1225, −0.0170].

**Pair states.** At their own cutoffs, PQVE34 had 34 pairs with both functions correct, 2 with both wrong, 67 with both flagged and 450 with both cleared; LAVE147 had 61, 22, 334 and 136. LAVE147 thus gained 27 pairs with both correct and 20 with both wrong, and had 47 fewer pairs with both functions on the same side of the cutoff. Pair-correct depends on these cutoffs, whereas the order of the two scores within a pair, and therefore pair-rank, does not.

**Transfer and project overlap.** Applied to PrimeVul without refitting, the Devign- and ReVeal-fitted models ranked PrimeVul functions at or below chance (AUROC 0.454 to 0.499); PQVE34 transferred from Devign reached pair-rank 0.529 [0.487, 0.571], without clear evidence above 0.5. This transfer is partial: the CodeT5 embeddings were recomputed, and LAVE147's score block uses the PrimeVul retrieval bank and E1 scores. With the available metadata, 17 PrimeVul test pairs belong to projects also present in Devign or ReVeal and 536 could not be classified, too few for a comparison.

## 5. Discussion

**Context response and ranking.** Both configurations responded to the example label, and neither changed any prediction when the identical prompt was repeated. The response took different forms. With Qwen, adding a labeled example raised the positive prediction rate and changed many decisions under a label flip, mostly away from the new label, without improving ranking; a random example ranked as well as the retrieved one. With Gemma, on the same functions and with the same user content, adding the example improved AUROC, and the scores moved toward the new label in most functions, although a locked cutoff far from 0.5 turned few of these shifts into changed decisions. The difference between the configurations lies at the example step, not at the graph step (Table 7). Because the configurations differ in model weights, system instruction and runtime together, these results identify where the difference arises but not which factor produces it.

**What the direction counts do and do not show.** A count of changed predictions does not show whether a prompt component helps: changes in both directions can leave AUROC unchanged, and scores can move consistently without crossing a cutoff. We therefore report the direction of score shifts, the change in decisions at a locked cutoff and the change in AUROC separately. The label alone, without the model, ranked functions only slightly above chance (AUROC about 0.55), so following the label is not by itself a route to better ranking. Gemma's score shifts toward the new label and its ranking gain at the example step occur together in these data, but neither analysis tests whether one causes the other.

**Value beyond supervised features.** A supervised classifier on frozen embeddings stayed well ahead of every prompt: SUP-LR reached AUROC 0.6559 and 0.7709 against 0.5305 and 0.5662 for Qwen B2 and 0.5896 and 0.6071 for Gemma B2. SUP-LR needs the labeled training split, which a prompt does not, and LAVE needs eight to fourteen calls to a model with 26 to 30 billion parameters per function. The registered tests did not confirm that the prompt scores add MCC to a classifier that already uses the code: E1 gave −0.0047 [−0.0478, 0.0376], and E2c +0.0094 [−0.0163, 0.0347] and −0.0122 [−0.0511, 0.0268]. These intervals are wide, and they allow a gain of 0.02 as well as a loss of similar size; they do not show that the methods are equivalent. On PrimeVul the eight scores did add ranking information (LAVE45 − PQVE34 ΔAUROC +0.0096 [0.0035, 0.0156], descriptive), which is too small to change decisions at the registered margin. The MCC gains of the development results came from test sets already examined during development.

**Paired evaluation.** On PrimeVul, LAVE147 classified both functions of a pair correctly more often than PQVE34, but ranked the vulnerable function above its patch less often. The ranking gap lies in the pairs where the patch is longer, and it shrinks to an interval around zero when the two length directions are weighted equally. A simple rule that prefers the shorter function ranked pairs better than every fitted model on this sample. Pair-level results on this benchmark should therefore be read together with the length composition of the pairs and with the positive prediction rate at the chosen cutoffs.

## 6. Threats to validity

**Scope.** The first study used one Qwen checkpoint on Devign and ReVeal. The extension evaluated Qwen on paired PrimeVul data and Gemma on the previously examined Devign and ReVeal functions. Our design does not include a Gemma evaluation on PrimeVul. The two configurations differ in more than model weights, and the paired results depend on the composition of this sample. The finding that a random example ranks as well as the retrieved one holds for Qwen; with Gemma, B2 exceeded B2-rand by 0.0303 and 0.0365 AUROC. B2 also needs a labeled example bank.

**Internal validity.** We inspected Qwen test data for B0, B1 and B2 before the first registration and Gemma-4 test metrics from an earlier hosted-API run before the second; the contrasts concerned are analyses of existing data. The retrospective B0/B1 thresholds change threshold-dependent results, particularly on Devign. We corrected the B1-full renderer and refitted SUP-LR after test exposure, and we corrected the E2c baseline features after the first E2 test tables; each change is dated and reported with its effect. In E1 the test score hashes were committed one minute after the labels were joined, so we have no independent record that fixes the E1 scores before the join. All three E1 models selected the strongest penalty on the grid. The post hoc analyses of Section 4.6 were specified before reading the labels they used, but after the registered results.

**Construct validity.** Function-level benchmark labels may contain errors or omit context from other functions. Filtering duplicates addresses identifiable training overlap. The 30-case ratings mostly reflect functional similarity and leave mechanism relevance and label noise for a larger review. Direction counts of score shifts do not identify the mechanism by which a model uses an example.

**Statistical validity.** The registered intervals of E1 and E2c are wide relative to their margins; rerunning the same 553 PrimeVul pairs would add no independent observations. Post hoc intervals are not adjusted for multiplicity, and several post hoc subsets are selected on model outputs. Historical API runs (Appendix D) are reported as exploratory context because outputs could change for identical prompts.

## 7. Conclusion

Adding a retrieved labeled example to a graph-augmented prompt improved the ranking of vulnerable functions for one model configuration and not for the other. On the same Devign and ReVeal functions with the same user content, the difference between the configurations arose at the example step and not at the graph step. Both configurations responded to the example label, in opposite directions, and the response was visible in the scores even where classifications did not change. In registered tests on new PrimeVul pairs with Qwen and on Devign and ReVeal with Gemma, combining prompt scores with supervised features did not confirm an MCC benefit, and on PrimeVul the pair-level ranking gap depended on the direction of the length difference. Reporting sensitivity to examples, ranking and incremental classification value separately is therefore necessary to judge whether a prompt component helps. These conclusions cover the checkpoints, prompt construction and benchmarks studied here. The protocol and analysis artifacts are available in the [OSF registration](https://osf.io/hpwyc/) (DOI 10.17605/OSF.IO/HPWYC) and the [project repository](https://github.com/kazunguyen/GRACE-summary); the extension is registered as [OSF 5fb7r](https://osf.io/5fb7r) (DOI 10.17605/OSF.IO/5FB7R), with locked inputs, weights and results in the [LAVE repository](https://github.com/HuuHieu03/lave-vulnerability-detection).

## Declarations

**Use of generative AI tools.** During this work the authors used Claude (Anthropic), an AI assistant accessed through Claude Code, to draft and check analysis scripts, to cross-check reported numbers against the source files, and to edit the language of the manuscript. The registered designs, the decision rules and the interpretation of the results are the authors' own. The authors reviewed and edited all generated material; each author verified the analyses and text of their own part, and the authors take full responsibility for the content. This statement will be adapted to the policy of the journal to which the manuscript is submitted.

**Data and code availability.** Registrations, analysis code, per-function scores and reproduction scripts are available at the links in Section 7 and Appendix G. Benchmark labels are not stored in the public score files; the rebuild scripts recover them from the published PrimeVul, Devign and ReVeal splits.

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
12. Cichoń, M., and Dmitruk, B. (2026). A Function-Level Vulnerability Score Measures Flag Rate More Than the Model: Protocol Effects on Paired Benchmarks. *NeurIPS 2026 Workshop on Trust-AI-Eval (TAE): Can We Trust AI Evaluation?*, paper 0283. [OpenReview](https://openreview.net/forum?id=3ieGYJTqzG) · [arXiv:2609.32890v2](https://arxiv.org/abs/2609.32890)
13. Bian, Y., Li, S., Wang, H., Chen, Y., Yang, Z., and Cui, Z. (2026). Mitigating fix reversal: Counterfactual constraints for function-level vulnerability detection. [Preprint](https://arxiv.org/abs/2611.24489)

## Appendix A. Sensitivity to train overlap

After excluding exact and near matches to training code, Qwen B2 − B0 ΔAUROC was −0.0204 [−0.0385, −0.0022] on Devign and −0.0242 [−0.0593, 0.0105] on ReVeal. Under the registered thresholds, ΔMCC was +0.0179 [−0.0211, 0.0573] and −0.0273 [−0.0695, 0.0168]; under the retrospective thresholds, −0.0497 [−0.0940, −0.0049] and −0.0339 [−0.0737, 0.0068]. The AUROC intervals still exclude a gain of 0.02, and the registered Devign MCC interval still permits a gain of 0.03.

## Appendix B. Graph evidence and contrastive examples (post hoc)

For the evidence-focused graph variant B1-H2 relative to B1, the groups with graph evidence gave ΔAUROC of +0.031 [−0.004, 0.065] (934 Devign functions) and +0.061 [−0.008, 0.127] (408 ReVeal functions); the groups without evidence gave +0.002 [−0.014, 0.019] and +0.002 [−0.020, 0.024]. The contrastive-pair configuration B3 used one fixed pair per dataset; relative to B2 at 0.5 it changed the positive prediction rate by −1.10 and +17.02 percentage points and AUROC by +0.0047 [−0.0135, 0.0228] and −0.0369 [−0.0650, −0.0079].

After the registered analysis we reran the B3 family with a pair chosen for each target (B3v2). On Devign a pair links a vulnerable training function to the non-vulnerable function matching its patched version; ReVeal has no commit metadata, so each vulnerable training function is paired with the non-vulnerable function ranked highest by the retriever. A rule-based script writes the key difference, two AI-simulated reviewers screened the candidates (not a human review), and a length filter kept 84 of 219 Devign and 201 of 1,522 ReVeal pairs. Three of the four validation cutoffs lay at the edge of the grid. Relative to B2, B3v2 changed AUROC by −0.0023 [−0.0201, 0.0151] on Devign and +0.0274 [−0.0001, 0.0545] on ReVeal, and MCC by −0.0546 [−0.0971, −0.0116] and +0.0207 [−0.0206, 0.0638]. B3v2 has no repeat run. [B3v2 deltas](https://github.com/kazunguyen/grace-diagnosis-and-lave/blob/cff656de88ca7622030d79048988dc08d1081d7c/GRACE/B3v2/evidence/b3_deltas.json)

## Appendix C. Routing (first study, registered)

A supervised classifier on the baseline features serves as the default decision. We compare a router trained on validation to predict where the model corrects the default, a confidence router, random selection over 20 seeds and an oracle that uses test labels. A repair occurs when the model corrects a default error; a harm when it replaces a correct default with an error. On Devign, always-negative and always-positive experts repaired 764 and 257 cases and harmed 998 and 713; on ReVeal, 201/116 and 114/1,843. The oracle reached 77.27% and 93.36% accuracy against default accuracies of 62.63% and 86.15%. The registered repair check uses the 95th percentile; the analysis code had used the 97.5th, and the criterion holds at both.

| Dataset | Budget | Queries | Router BA | Random BA (mean) | Router repairs / harms |
|---|---:|---:|---:|---:|---:|
| Devign | 5% | 137 | 0.6448 | 0.6336 | 34 / 15 |
| Devign | 10% | 274 | 0.6475 | 0.6280 | 54 / 26 |
| Devign | 25% | 683 | 0.6444 | 0.6109 | 127 / 96 |
| ReVeal | 5% | 114 | 0.6643 | 0.6943 | 47 / 24 |
| ReVeal | 10% | 228 | 0.6402 | 0.6888 | 68 / 41 |
| ReVeal | 25% | 569 | 0.6065 | 0.6651 | 85 / 93 |

On the same routed functions at 10%, B2 differed from a benign answer by +0.0057 [−0.0046, 0.0162] balanced accuracy on Devign and +0.0578 [0.0323, 0.0854] on ReVeal, while overall balanced accuracy on ReVeal fell relative to the default alone (0.6402 against 0.7030).

## Appendix D. Historical API runs

Before the open-weight replication, we explored GRACE variants through commercial APIs. An audit reproduced metrics for 36 full-test runs (18 per dataset) to within 0.001. Test MCC ranged from 0.0510 to 0.1079 on Devign and from −0.0088 to 0.0706 on ReVeal across configurations. The audit recorded six changed labels under identical prompt hashes in two calls and 9,206 empty provider responses, so these runs serve only as exploratory context. [All 36 runs](https://github.com/kazunguyen/GRACE-summary/blob/main/%5BOfficial%5D-Paper/evidence/historical_api_36.csv)

## Appendix E. LAVE on the development test sets (post hoc)

These test sets had been examined during method development. MCC uses each model's validation cutoff. 149 denotes the 14-call LAVE, 47 the same model without interactions, and 34 PQVE34. The upper block uses a uniform penalty, the lower block a tenfold penalty on the interactions.

| Penalty | Dataset | Contrast | ΔAUROC | ΔAP | ΔMCC |
|---|---|---|---:|---:|---:|
| Uniform | Devign | 149 − 34 | +0.0230 [+0.0099, +0.0367] | +0.0149 [−0.0027, +0.0327] | +0.0613 [+0.0275, +0.0941] |
| Uniform | ReVeal | 149 − 34 | +0.0267 [+0.0066, +0.0467] | +0.1295 [+0.0833, +0.1713] | +0.0701 [+0.0227, +0.1174] |
| Uniform | Devign | 149 − 47 | +0.0083 [−0.0022, +0.0186] | −0.0038 [−0.0192, +0.0117] | +0.0136 [−0.0163, +0.0428] |
| Uniform | ReVeal | 149 − 47 | +0.0171 [−0.0034, +0.0375] | +0.0794 [+0.0390, +0.1142] | +0.0426 [−0.0008, +0.0867] |
| Uniform | Devign | 47 − 34 | +0.0147 [+0.0062, +0.0230] | +0.0187 [+0.0086, +0.0287] | +0.0477 [+0.0203, +0.0741] |
| Uniform | ReVeal | 47 − 34 | +0.0097 [−0.0018, +0.0214] | +0.0501 [+0.0324, +0.0692] | +0.0274 [−0.0061, +0.0603] |
| Tenfold | Devign | 149 − 34 | +0.0290 [+0.0182, +0.0401] | +0.0292 [+0.0150, +0.0434] | +0.0428 [+0.0106, +0.0735] |
| Tenfold | ReVeal | 149 − 34 | +0.0251 [+0.0141, +0.0361] | +0.1096 [+0.0772, +0.1445] | +0.0396 [+0.0001, +0.0783] |
| Tenfold | Devign | 149 − 47 | +0.0143 [+0.0073, +0.0215] | +0.0104 [+0.0000, +0.0210] | −0.0049 [−0.0322, +0.0224] |
| Tenfold | ReVeal | 149 − 47 | +0.0154 [+0.0062, +0.0244] | +0.0595 [+0.0363, +0.0846] | +0.0122 [−0.0243, +0.0489] |

In the post hoc bridge with fixed components, the models without interactions did not differ in AUROC between 14 and 8 calls (+0.001 [−0.001, 0.002] and +0.002 [−0.007, 0.011]); the interactions raised ReVeal AP (149 − 47: +0.080 [0.039, 0.115]; 147 − 45: +0.064 [0.024, 0.101]) and left the Devign intervals around zero. [Uniform](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen1/benchmark.json) · [Tenfold](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/536427edb5fb007fd2fbfa3cc71a4f48cf1088b8/LAVE_Ablations/results/pen10/benchmark.json)

## Appendix F. E1 subsets (registered descriptive)

**Table F1. Pairs whose two functions both have a code property graph (1,048 functions, 524 pairs, 514 commits).** *Source:* [`metrics.csv`](https://github.com/HuuHieu03/lave-vulnerability-detection/blob/05fc14f/docs/osf/e1_test_results_20261211/metrics.csv), population `complete_cpg`.

| Model or contrast | MCC | AUROC | AP | Pair-correct | Pair-rank |
|---|---:|---:|---:|---:|---:|
| PQVE34 | 0.0820 [0.0542, 0.1119] | 0.5603 [0.5500, 0.5717] | 0.5587 [0.5483, 0.5748] | 0.0630 [0.0423, 0.0846] | 0.7281 [0.6897, 0.7662] |
| LAVE45 | 0.0916 [0.0639, 0.1218] | 0.5701 [0.5580, 0.5833] | 0.5677 [0.5550, 0.5846] | 0.1031 [0.0776, 0.1300] | 0.6851 [0.6449, 0.7243] |
| LAVE147 | 0.0779 [0.0427, 0.1132] | 0.5746 [0.5568, 0.5934] | 0.5674 [0.5497, 0.5902] | 0.1145 [0.0878, 0.1412] | 0.6412 [0.6004, 0.6825] |
| LAVE147 − PQVE34 | −0.0041 [−0.0479, +0.0399] | +0.0144 [−0.0015, +0.0301] | +0.0087 [−0.0098, +0.0276] | +0.0515 [+0.0172, +0.0840] | −0.0868 [−0.1348, −0.0392] |
| LAVE147 − LAVE45 | −0.0136 [−0.0524, +0.0230] | +0.0045 [−0.0099, +0.0189] | −0.0003 [−0.0184, +0.0183] | +0.0115 [−0.0172, +0.0398] | −0.0439 [−0.0894, +0.0038] |
| LAVE45 − PQVE34 | +0.0095 [−0.0308, +0.0498] | +0.0098 [+0.0037, +0.0157] | +0.0090 [+0.0026, +0.0147] | +0.0401 [+0.0076, +0.0731] | −0.0429 [−0.0802, −0.0057] |

**Table F2. Pairs without a function flagged as a near duplicate of training code (1,030 functions, 515 pairs, 503 commits).** *Source:* same file, population `no_near_train`.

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
| Tables 2 and 3, Section 4.2, Section 4.5, Appendices A and C | GRACE-summary, commit bc4b745: `Runs-management/analysis_pa1_20261111/full_tables/`; SUP-LR refit in `reproduction/donor_sup_tol1e8_20261207/` |
| Tables 4 and 5 | LAVE repository, commits 7a6e541 (E2a, E2b) and 243fde2 (corrected E2c) |
| Table 6, Tables F1 and F2 | LAVE repository, commit 05fc14f: `docs/osf/e1_test_results_20261211/metrics.csv` |
| E1 sensitivity analyses; 14 versus 8 calls | LAVE repository, commits 0c71f82 and 243fde2 |
| Section 4.6, Tables 7 to 10 | LAVE repository, commit 5566fa1: `docs/osf/cpu_analyses_20261214/` (rules in `RULES.md`), and the additional analyses of 16 December 2026 (tables 01 to 11) |
| Appendix E | LAVE repository, commit 536427e: `evaluating/results/` and `LAVE_Ablations/results/` |
