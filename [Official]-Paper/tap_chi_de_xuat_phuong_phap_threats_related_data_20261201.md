# Đề xuất bổ sung cho bản nộp tạp chí: phương pháp, threats to validity, related work, data availability

**Đích sử dụng:** bài tạp chí (Q2+). File này không phục vụ trực tiếp mốc luận văn.
**Ngày soạn:** 01/12/2026, Hiếu soạn. Bản thảo `paper_draft_v1*.md` chưa bị sửa. Dũng duyệt từng mục rồi mới dán vào.
**Cách đọc:** mỗi mục có phần ghi chú tiếng Việt cho nhóm, và đoạn tiếng Anh có thể dán thẳng vào bài. Chỗ đánh dấu **[KIỂM]** cần Dũng xác nhận trước khi dùng.

Các mục:
1. Mục 3.2 viết đầy đủ: graph, truy hồi, prompt, chấm điểm, khác biệt so với GRACE gốc.
2. Mục 6 Threats to validity viết mở rộng.
3. Related work: danh sách tài liệu đã kiểm và đoạn văn đề xuất.
4. Data availability và kế hoạch DOI.

---

## 1. Phương pháp đầy đủ (thay cho §3.2 hiện tại)

### Ghi chú cho nhóm

- Mục 3.2 hiện tại khoảng 150 từ, chưa đủ để người khác dựng lại prompt.
- Mọi chi tiết dưới đây lấy từ code đã chạy:
  - Dựng prompt: `01_Author_Baseline_Unified/diagnostic_kit/src/grace_diag/probes.py`
  - Truy hồi: `retrieval_engine.py`, `embedding_engine.py`, `graph_extractor.py`
  - Làm sạch kho: `freeze_research_data.py`
- Số liệu thống kê prompt tính từ records B2 test seed 42. Trường `tokens` của records ghi lại số token và cờ cắt.
- **[KIỂM]**
  - Phiên bản Joern chưa ghi ở đâu trong repo; chỉ biết đường dẫn `joern-cli` trên WSL.
  - Records B2 do runner Kaggle sinh, không phải `probes.py`. Hai nơi được coi là cùng thứ tự khối và cùng ngân sách, nhưng Dũng nên xác nhận B2 dùng đúng renderer Figure 6 của kit.

### Đoạn đề xuất (EN)

> **3.2 Model, prompts and experimental arms**
>
> **Model and scoring.** We use Qwen3-Coder-30B-A3B-Instruct (GGUF, Q4_K_M; SHA-256 `f6050b4d…`) through `llama-cpp-python` 0.3.16 with an 8,192-token context. The model's chat template wraps each prompt with a generation prompt, and decoding is greedy. We do not parse generated text. Instead, we read the log-probabilities of the tokens `0` and `1` at the first output position, with no constraint on the first token. The score is `s = p(1) / (p(0) + p(1))`, which equals the sigmoid of the logit difference. Every B2 test prompt produced a finite score, and the greedy token was `0` or `1` in all 5,006 cases. The scores are used for ranking. Classifications apply cutoffs selected on validation (Section 3.4).
>
> **Prompt layout.** All arms share one template with blocks in a fixed order, separated by blank lines:
> 1. a role sentence ("You are now an excellent programmer. You are conducting a function vulnerability detection task for C/C++ language.");
> 2. the target function;
> 3. the question ("In the above code snippet, check for potential security vulnerabilities and answer with a single digit: 1 if Vulnerable, 0 if Non-vulnerable.");
> 4. the node list and the edge list, each under a fixed header;
> 5. the demonstration block;
> 6. the answer cue "Answer (0 or 1):".
>
> An arm omits a block it does not use. The renderer raises an error if any target label field reaches it. Token counts use the model tokenizer.
> - Each block has a budget: the target code is capped at 3,000 tokens, and the graph and the demonstration at 1,500 tokens each. The full chat-formatted prompt must leave 64 tokens free within the 8,192-token context.
> - Truncation keeps the beginning of the text.
> - On the B2 test prompts, the target code was truncated for 47 Devign and 47 ReVeal functions, and the demonstration for 200 and 88. The median prompt length was 2,112 tokens on Devign and 1,901 on ReVeal, with a maximum of 6,077.
>
> **Graph context.** We extract a code property graph for each function with Joern (`joern-parse`, then `joern-export --repr all --format graphml`) **[KIỂM: Joern version]**. The B1 renderer takes the first 40 nodes in export order and keeps up to 80 edges whose endpoints are both among the kept nodes.
> - Each node appears as `Node {id}: ({type}) '{code}'`, with the code fragment cut at 40 characters.
> - Each edge appears as `Edge: Node {src} -> {type} -> Node {dst}`.
> - Among the B2 test prompts, the 40-node cap was reached for 2,126 of 2,732 Devign and 1,484 of 2,274 ReVeal functions. The median number of rendered edges was 14, and no prompt reached the 80-edge cap.
> - Joern produced no graph for 2 Devign and 23 ReVeal test functions. Their graph blocks state that node and edge information is unavailable.
>
> Thus "graph context" in this study means a prefix of the exported graph, not the whole CPG.
>
> **Retrieval bank.** Demonstrations come from the training splits after cleaning. We normalize each function to its C/C++ lexical tokens, removing comments and formatting whitespace while keeping literals, and hash the token list. We then group exact duplicates and apply three rules:
> - remove any group that also occurs in validation or test;
> - discard groups whose members carry conflicting labels;
> - keep one representative of each remaining group.
>
> The cleaned banks contain 21,691 Devign and 17,636 ReVeal functions. Separately, we flag test functions with a token 3-gram Jaccard similarity of at least 0.90 to any training function; these flags define the overlap-filtered test partition.
>
> **Retrieval.** We follow the released GRACE code rather than the paper's description (Table X):
> 1. Embed each function with CodeT5-base, using masked mean pooling over at most 512 input tokens.
> 2. Whiten the embeddings with a transform fitted on the bank, reducing them to 256 dimensions.
> 3. Rank bank functions by inner product with the target. Remove any candidate whose code hash equals the target's, then keep the top 50.
> 4. Rerank the top five semantic candidates by `0.7 · Jaccard(code) + 0.3 · ratio(AST)`. Here, Jaccard is computed on whitespace-separated code tokens, and the AST term is the `difflib` sequence-matching ratio between the node-type sequences of the two graphs.
> 5. Use the highest-scoring candidate as the single demonstration.
>
> We ran retrieval once and froze the selected demonstration for each target. B2-nolabel, B2-labelonly, B2-flip and B2-rep reuse that demonstration. B2-rand draws a bank function with a seed derived from the target ID.
>
> **Demonstration wording.** The arms differ only in the demonstration block:
> - **B2:** "The following is an example, and it is {Vulnerable | Non-vulnerable}." followed by the example code.
> - **B2-flip:** the same sentence with the label word inverted.
> - **B2-nolabel:** "The following is a related example." followed by the example code.
> - **B2-labelonly:** "A function similar to the one above was labelled {…}." with no example code.
> - **B2-rand:** the B2 wording with a random bank function.
>
> **Graph controls.**
> - **B1-shuf** replaces the target graph with the graph of another bank function whose node count lies within ±10% of the target's, using a target-seeded draw.
> - **B1-full** fills the 1,500-token graph budget within the same 40/80 ceiling. It keeps all eligible edges for the largest node prefix that fits.

### Bảng đề xuất: khác biệt so với GRACE gốc (EN, gợi ý đặt thành Table X)

**[KIỂM]** Cột "GRACE (code)" lấy từ phân tích mã tác giả trong `01_Author_Baseline_Unified/ARCHITECTURE_DECISIONS.md`. Cần đối chiếu lại với repo GRACE công khai trước khi nộp, và thêm link commit của repo đó.

| Component | GRACE (paper) | GRACE (released code) | This study |
|---|---|---|---|
| Model | GPT-4 via API | GPT-4 via API; no temperature or seed set | Qwen3-Coder-30B-A3B-Instruct, Q4_K_M, local; greedy |
| Output | Label | Prompt asks for "Vulnerable"/"Non-vulnerable"; parser checks "0"/"1" | Score from first-token log-probabilities of `0`/`1` |
| Retrieval projection | t-SNE, L2 distance | CodeT5 + whitening, inner product | As released code (256-dim whitening) |
| Reranking | Lexical + syntactic similarity | 0.7 Jaccard + 0.3 AST ratio over top 5 of 50 | As released code |
| Demonstrations | 1 | 1 | 1, frozen per target |
| Length limits | Not stated in tokens | Character cuts: code 4,000, nodes 2,000, edges 2,000, example 4,000 | Token budgets 3,000 / 1,500 / 1,500; 8,192 context |
| Graph | CPG nodes and edges | Character-truncated node and edge strings | Closed prefix of 40 nodes, ≤80 edges |
| Bank cleaning | Not described | None | Duplicates, label conflicts and held-out overlap removed |
| Datasets | Devign, ReVeal, Big-Vul | — | Devign, ReVeal (official splits) |

---

## 2. Threats to validity mở rộng (thay cho §6 hiện tại)

### Ghi chú cho nhóm

- Bản thảo hiện có ba đoạn. Các tạp chí SE thường chờ cấu trúc internal / construct / external / conclusion (statistical), cộng thêm reliability.
- Thêm vào so với bản hiện tại:
  - Graph thực chất là prefix của CPG.
  - Cặp có lỗi và đã sửa trong dữ liệu.
  - Thứ tự khối prompt.
  - Lượng tử hóa.
  - Các phân tích thăm dò không hiệu chỉnh đa so sánh, gồm cả phân tích chiều đảo nhãn ngày 01/12.
  - File spec không nằm trong git.
- Nếu Dũng chưa đưa phân tích chiều đảo nhãn vào bài thì bỏ câu liên quan trong đoạn internal.

### Đoạn đề xuất (EN)

> **Internal validity.**
> - We inspected Tier 1 test metrics and 230 raw B2-flip labels before registration. Comparisons based on those results are evidence from existing data, not confirmatory tests. Excluding the 225 B2-flip predictions kept from that run barely changes the Devign flip rate (20.2% vs 20.3% of predictions changed).
> - We recomputed the B0/B1 thresholds and corrected the B1-full renderer after test exposure. We therefore report both threshold sets and treat the graph-budget comparison as descriptive.
> - ReVeal B2-rand seeds 42 and 43 combine two runtime contracts; seed 44 repeats the contrast under one contract.
> - Step 6 was rerun after a donor correction that affected 66 Devign rows. No verdict changed.
> - We refitted the SUP-LR anchor on the cleaned retrieval bank after test exposure, so that the anchor and the prompts use the same training data. The Devign SUP-LR − B2 estimate fell from 0.1593 to 0.1425 MCC and no longer meets the 0.15 margin; the ReVeal estimate fell from 0.1939 to 0.1752 and still meets it. The Step 6 meta-models still use the original anchor features.
> - Exploratory analyses, including the direction of label-flip changes, were defined after we had seen the results and carry no multiplicity adjustment.
>
> **Construct validity.**
> - Benchmark labels are noisy and function-level. Croft et al. report label inaccuracy of 20–71% across vulnerability datasets, so absolute scores and the SUP-LR gap may partly reflect learnable dataset artifacts.
> - Devign contains vulnerable and patched versions of the same functions (Risse and Böhme). We found that near-identical retrieved examples usually carry the opposite label, so the retrieval comparisons partly measure how the model treats such pairs.
> - "Graph context" denotes the first 40 exported CPG nodes and the edges among them. It is not the whole program graph. A different serialization could change the graph contrasts.
> - The score uses only the first output token. It measures the model's immediate preference, not its reasoning.
>
> **External validity.**
> - We evaluated one open-weight model at one quantization level, one prompt template with a fixed block order, one demonstration per prompt, and two C/C++ benchmarks drawn from a small number of projects.
> - Label effects in in-context learning vary with model scale and instruction tuning (Wei et al.) and with demonstration order (Lu et al.). Our findings may not transfer to GPT-4, which the original study used, or to other prompt layouts.
> - We did not evaluate Big-Vul.
>
> **Conclusion (statistical) validity.**
> - Intervals come from a paired cluster bootstrap over commits (Devign) and source files (ReVeal), so they assume independence between clusters.
> - Holm adjustment covers the 22 MCC comparisons of Table B within each threshold policy; other analyses are unadjusted.
> - McNemar tests compare arms at their own cutoffs. A significant result can therefore reflect a shift in operating point rather than better ranking, which is why AUROC is reported alongside.
> - Decisions use pre-specified margins (0.02 AUROC; 0.03 MCC; 0.02 MCC for the meta-model). An interval that excludes a margin does not rule out smaller effects.
>
> **Reliability.**
> - Repeating B2 with an isolated cache reproduced every score exactly, so the reported differences do not stem from nondeterministic inference on this backend.
> - All tables can be rebuilt from stored scores with the reproduction package without a GPU. The frozen prompt specifications (about 1.4 GB) are archived separately and verified by SHA-256 (Section "Data availability").

---

## 3. Related work: tài liệu đã kiểm và đoạn đề xuất

### Ghi chú cho nhóm

- Mỗi tài liệu dưới đây đã được tìm và đối chiếu tiêu đề, tác giả và nơi đăng trên trang arXiv, ACL Anthology, USENIX, PMLR hoặc trang hội nghị ngày 01/12/2026.
- Cột "Dùng để" ghi rõ câu nào trong bài sẽ dựa vào tài liệu đó.
- **[KIỂM]** Hai bài của Kaniewski et al.:
  - arXiv 2606.04739 có trang abstract rõ ràng.
  - arXiv 2609.37669 xác nhận được tiêu đề qua file PDF, nhưng danh sách tác giả chỉ thấy qua trang tổng hợp. Cần mở `arxiv.org/abs/2609.37669` để chốt; bản thảo hiện đã trích bài này.
- Ding et al. đã được ICSE 2025 nhận, nên cập nhật trích dẫn từ "Preprint" thành ICSE 2025.
- Wei et al. (2023) trước đây ghi "cần kiểm" trong file đề xuất ngày 30/11. Nay đã kiểm.

| # | Tài liệu | Nơi đăng | Đã kiểm qua | Dùng để |
|---|---|---|---|---|
| 1 | Wei, J. et al. (2023). Larger language models do in-context learning differently. | arXiv 2303.03846 | [arXiv](https://arxiv.org/abs/2303.03846), [Google Research blog](https://research.google/blog/larger-language-models-do-in-context-learning-differently/) | Mô hình lớn có thể đi theo nhãn bị đảo; mô hình instruction-tuned ít bỏ prior hơn. Đối chiếu với phát hiện mô hình đi ngược nhãn khi có mã ví dụ. |
| 2 | Min, S. et al. (2022). Rethinking the Role of Demonstrations. | EMNLP 2022 | đã có trong bản thảo | Tách vai trò của mã ví dụ và nhãn. |
| 3 | Zhao, T. Z. et al. (2021). Calibrate Before Use. | ICML 2021, PMLR 139:12697–12706 | [PMLR](https://proceedings.mlr.press/v139/zhao21c.html) | Thiên lệch nhãn đa số và nhãn gần cuối prompt. Ví dụ đứng ngay trước "Answer" nên dự đoán theo recency bias sẽ là đi theo nhãn, trái với quan sát của nhóm. |
| 4 | Lu, Y. et al. (2022). Fantastically Ordered Prompts and Where to Find Them. | ACL 2022 | [ACL Anthology](https://aclanthology.org/2022.acl-long.556) | Độ nhạy theo thứ tự ví dụ; dùng trong threats (external). |
| 5 | Ding, Y. et al. (2025). Vulnerability Detection with Code Language Models: How Far Are We? | ICSE 2025 | [arXiv](https://arxiv.org/abs/2403.18624) | Nhãn nhiễu, rò rỉ train/test, đánh giá theo cặp; LLM gần mức ngẫu nhiên trên PrimeVul. |
| 6 | Croft, R., Babar, M. A., Kholoosi, M. (2023). Data Quality for Software Vulnerability Datasets. | ICSE 2023 | [arXiv](https://arxiv.org/abs/2301.05456), [ICSE](https://conf.researchr.org/details/icse-2023/icse-2023-technical-track/45/Data-Quality-for-Software-Vulnerability-Datasets) | Nhãn sai 20–71%, trùng lặp 17–99%; lý do làm sạch kho và lọc trùng. |
| 7 | Risse, N., Böhme, M. (2024). Uncovering the Limits of Machine Learning for Automatic Vulnerability Detection. | USENIX Security 2024, pp. 4247–4264 | [USENIX](https://usenix.org/conference/usenixsecurity24/presentation/risse) | Mô hình không phân biệt được bản có lỗi và bản đã sửa; VulnPatchPairs xây từ Devign. Giải thích nhóm ví dụ gần trùng nhưng mang nhãn ngược. |
| 8 | Ullah, S. et al. (2024). LLMs Cannot Reliably Identify and Reason About Security Vulnerabilities (Yet?). | IEEE S&P 2024, pp. 862–880, DOI 10.1109/SP54263.2024.00210 | [arXiv](https://arxiv.org/abs/2312.12575) | LLM có tỷ lệ báo động giả cao, coi bản đã sửa là còn lỗi, không tất định giữa các lần chạy. Đối chiếu với kết quả B2-rep tất định. |
| 9 | Steenhoek, B. et al. (2024). To Err is Machine: Vulnerability Detection Challenges LLM Reasoning. | arXiv 2403.17218 (chưa thấy nơi đăng chính thức) | [arXiv](https://arxiv.org/abs/2403.17218) | Balanced accuracy khoảng 54,5%; lỗi suy luận về bounds/NULL. Đặt kết quả B0–B2 vào bối cảnh. |
| 10 | Du, X. et al. Vul-RAG. | TOSEM 2026, DOI 10.1145/3797277 **[KIỂM DOI]** | [arXiv](https://arxiv.org/abs/2406.11147) | RAG ở mức tri thức; LLM khó tách bản có lỗi với bản đã sửa. |
| 11 | Kaniewski, S., Schmidt, F., Heer, T. (2026). Revisiting Vul-RAG: Reproducibility and Replicability of RAG-based Vulnerability Detection with Open-Weight Models. | arXiv 2606.04739 | [arXiv](https://arxiv.org/abs/2606.04739) | Bài cùng loại: tái lập RAG phát hiện lỗ hổng bằng mô hình open-weight. Pairwise accuracy dừng ở khoảng 0,30. |
| 12 | Kaniewski, S. et al. (2026). Retrieve, Reproduce, Reveal. | arXiv 2609.37669 | [PDF](https://arxiv.org/pdf/2609.37669) **[KIỂM tác giả]** | Đã có trong bản thảo. |
| 13 | Chen, Y. et al. (2023). DiverseVul. | RAID 2023, DOI 10.1145/3607199.3607242 | [arXiv](https://arxiv.org/abs/2304.00409) | Bối cảnh bộ dữ liệu; khó tổng quát sang dự án mới. |
| 14 | Fan, J. et al. (2020). A C/C++ Code Vulnerability Dataset with Code Changes and CVE Summaries (Big-Vul). | MSR 2020, DOI 10.1145/3379597.3387501 | [MSR](https://2020.msrconf.org/details/msr-2020-Data-showcase/18/A-C-C-Code-Vulnerability-Dataset-with-Code-Changes-and-CVE-Summaries) | Giải thích vì sao không đánh giá Big-Vul (threats, external). |
| 15 | Trad, F., Chehab, A. (2025). Retrieval-Augmented Few-Shot Prompting Versus Fine-Tuning for Code Vulnerability Detection. | FLLM 2025, arXiv 2512.04106 | [arXiv](https://arxiv.org/abs/2512.04106) | Fine-tuned CodeBERT vượt prompting có truy hồi. Đặt cạnh kết quả SUP-LR vượt B2. |
| 16 | Ralph, P. (ed.) (2021). Empirical Standards for Software Engineering Research. | arXiv 2010.03525 | [arXiv](https://arxiv.org/abs/2010.03525) | Chuẩn báo cáo và registered reports; trích ở phần đăng ký trước. |

### Đoạn đề xuất cho §2 (EN, thay đoạn 2–3 hiện tại)

> **LLM-based vulnerability detection.** Evaluations of general and code LLMs report weak and unstable detection. Ullah et al. found high false-positive rates, answers that changed across runs, and patched code flagged as vulnerable. Steenhoek et al. reported balanced accuracy near 55% and traced errors to reasoning about bounds, NULL checks and pointers. Ding et al. showed that label noise and train–test leakage inflate benchmark results, and that LLMs approach chance under a pairwise evaluation of vulnerable and fixed code.
>
> Retrieval has been proposed as a remedy. GRACE retrieves similar labeled functions, and Vul-RAG retrieves vulnerability knowledge. Recent reproductions with open-weight models report that such gains depend on the backbone and that pairwise accuracy plateaus near 0.30 (Kaniewski et al., 2026a; 2026b). Fine-tuned encoders still outperform retrieval-augmented prompting in direct comparisons (Trad and Chehab).
>
> **Benchmark quality.** Croft et al. found that 20–71% of labels in vulnerability datasets were inaccurate and 17–99% of data points were duplicates. Risse and Böhme showed that models trained on Devign often fail to separate a vulnerable function from its patched version. Both findings bear directly on retrieval: a near-duplicate example may be the other side of a fix. We therefore clean the retrieval bank, report an overlap-filtered partition, and analyze how predictions depend on example similarity.
>
> **What demonstrations convey.** Min et al. found that demonstrations help mainly by exposing the input distribution, label space and format, and much less through the correct input–label mapping. Wei et al. showed that sufficiently large models can follow flipped labels, while instruction tuning strengthens reliance on semantic priors. Zhao et al. documented majority-label and recency biases, and Lu et al. documented sensitivity to demonstration order. Our probes separate the example code from its label (B2-nolabel, B2-labelonly, B2-flip) to test which of these accounts fits a code model on vulnerability detection.

---

## 4. Data availability và kế hoạch DOI

### Ghi chú cho nhóm

**Hiện trạng:**
- Mã, records, ngưỡng, kết quả phân tích và gói `reproduction/` đều nằm trong repo GitHub của Dũng.
- Riêng 4 file spec 15 arm (khoảng 1,4 GB) chỉ có trên máy nhóm.
  - Hash của hai file test có trong `11_Arm_B1H2_Evidence/kaggle_b1h2_test_20261106/delivery_manifest.json`.
  - `CHANGES_AFTER_PREREG.md` có ghi việc giữ các ZIP spec trên 100 MiB ở máy, đoạn "Four original ZIP specs exceed 100 MiB".
- Records test công khai trong `runs/public_redacted/` đã bỏ nhãn.

**Kế hoạch đề xuất:** chưa làm gì; cần thầy và Dũng đồng ý.
1. Sau khi merge vào `baseline-unified`, gắn tag phát hành (ví dụ `paper-v1`) và lưu trữ qua Zenodo–GitHub để có DOI cho mã và records.
2. Tạo một bản ghi Zenodo riêng cho 4 file spec và kho ví dụ đã làm sạch, kèm manifest SHA-256. Zenodo nhận tới 50 GB mỗi bản ghi **[KIỂM giới hạn hiện hành]**.
3. Trong bài, thay link `github.com/.../blob/<commit>` bằng DOI. Có thể giữ link commit trong phụ lục.

**Việc phải kiểm trước khi công bố** **[KIỂM]**:
- (a) Repo chưa có file `LICENSE`. Cần chọn giấy phép cho mã (ví dụ MIT hoặc Apache-2.0) và cho dữ liệu phái sinh.
- (b) Điều khoản phân phối lại của Devign và ReVeal. Spec chứa nguyên mã nguồn FFmpeg/QEMU (Devign) và Chromium/Debian (ReVeal), là mã GPL/LGPL và giấy phép khác. Nếu không chắc, chỉ phát hành ID cùng script dựng lại spec.
- (c) Giấy phép Qwen3-Coder; bài chỉ ghi checkpoint và hash, không phân phối lại model.
- (d) Chính sách ẩn danh của tạp chí. Nếu tạp chí phản biện mù đôi, cần bản artifact ẩn danh và phải bỏ tên trong link OSF/GitHub khi nộp.
- (e) DOI của bản đăng ký OSF. Mẫu DOI OSF thường là `10.17605/OSF.IO/FQGH2`; cần xác nhận trên trang OSF.

### Đoạn đề xuất (EN)

> **Data availability.** The registration, analysis plan and exposure ledger are on OSF (https://osf.io/fqgh2; DOI **[KIỂM]**). The archive at **[DOI mã và records]** contains:
> - the prompt renderer;
> - the inference runner configuration;
> - per-function scores for all arms;
> - the threshold files;
> - the analysis scripts;
> - a reproduction package that rebuilds Tables A–D and the paired-analysis ledger from stored scores without a GPU, in about 50 minutes on a laptop.
> - the donor-bank SUP-LR scores and the script that exports them from the supervised pipeline.
>
> The frozen prompt specifications and the cleaned retrieval banks are archived at **[DOI dữ liệu]** with SHA-256 manifests. We do not redistribute the model; the checkpoint is identified by repository, revision and file hash. **[Nếu điều khoản dữ liệu không cho phân phối lại mã nguồn: "Because the benchmarks contain third-party source code, we release function identifiers and the scripts that rebuild the specifications from the official Devign and ReVeal releases."]**

---

## 5. Việc còn lại sau file này (phía tạp chí)

| Việc | Ai | Phụ thuộc |
|---|---|---|
| Duyệt và dán mục 1–4 vào bản thảo EN, rồi dịch sang bản VI nếu cần | Dũng | — |
| Điền các chỗ [KIỂM]: phiên bản Joern, renderer B2, đối chiếu repo GRACE, tác giả arXiv 2609.37669, DOI Vul-RAG, DOI OSF | Dũng / Hiếu | — |
| Chọn giấy phép, kiểm điều khoản dữ liệu | Nhóm và thầy | (b) quyết định cách phát hành spec |
| Chuyển template, highlights, cover letter | Nhóm | Thầy chốt tạp chí |
| Tạo DOI và thay link trong bài | Nhóm | Bài chốt, đã merge |
