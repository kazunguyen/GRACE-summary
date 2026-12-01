# Đề xuất sửa bản thảo theo góp ý của thầy ngày 30/11 (bản nháp để Dũng duyệt)

File này **chưa sửa** `paper_draft_v1.md` và `paper_draft_v1_vi.md`. Mỗi mục ghi vị trí, lý do theo góp ý của thầy, đoạn hiện tại (tóm tắt) và đoạn đề xuất bằng cả tiếng Anh và tiếng Việt để chép thẳng vào bản thảo. Dũng duyệt từng mục: giữ, sửa hoặc bỏ. Số liệu trong file đều lấy từ các bảng đã đối soát (`[Official]-Paper/evidence/`, sổ PA1, Step 6 B2 chuẩn); không có số mới.

Phạm vi: mục 1 (đặt ngưỡng đăng ký cạnh ngưỡng hồi cứu, ghi kết quả đã xem trước khi đăng ký) và mục 2 (giới hạn phát biểu ở tiêu đề, tóm tắt, giới thiệu, kết luận; viết lại công trình liên quan). Chưa gồm phần Ext20 và phụ lục C2/B1-H2/v5.

---

## Mục 1. Ngưỡng đăng ký và ngưỡng hồi cứu đặt cạnh nhau; kết quả đã xem trước khi đăng ký

Góp ý của thầy: "Các bạn nên đặt kết quả theo ngưỡng đã đăng ký và ngưỡng hiệu chỉnh hồi cứu cạnh nhau, đồng thời ghi rõ những kết quả nào nhóm đã xem trước khi đăng ký trên OSF."

### Căn cứ về mức độ tiếp xúc

Lấy từ bảng kê tiếp xúc trong `preregistration_en.md` (§1.2), cột `exposure_status` của Bảng B kit và `Runs-management/RUNS.md`:

| Kết quả | Trước khi đăng ký (03/11) đã xem gì |
|---|---|
| B0, B1, B2 trên test cả hai bộ | MCC, AUROC (B0, B2 có cả confusion matrix) |
| B2-flip test Devign | Nhãn thô của 230 dự đoán (lượt I-06). Lượt I-10 dùng trong bài chạy lại 5 dự đoán và giữ 225 dự đoán của I-06; 2.502 dự đoán còn lại chạy sau đăng ký |
| B2-flip test ReVeal, B2-rep, B2-rand, B2-nolabel, B2-labelonly, B1-shuf, B1-full, B1-H2, B3, SUP-*, Step 6 | Chưa chạy hoặc chưa xem chỉ số test |
| Ngưỡng hồi cứu B0/B1 | Tính lại ngày 06/11, sau khi đã xem test |

Hệ quả: mọi phép so chỉ giữa B0, B1, B2 (B2 − B0, B1 − B0, B2 − B1) là phân tích trên dữ liệu đã xem. Các phép so có một nhánh mới (B2 − B2-rand, B2-nolabel − B1, B2-labelonly − B1, B1 − B1-shuf, SUP-LR − B2) chỉ có một nhánh đã xem. Bảng C: B2 đã xem, B2-flip Devign có 225/2.732 dự đoán đã xem nhãn thô.

### 1a. Bảng A: hai cột MCC thay cho một cột và một đoạn ghi chú

Hiện tại: cột MCC dùng ngưỡng hồi cứu cho B0/B1; số theo ngưỡng đăng ký nằm ở đoạn "B0 and B1 MCC at the registered thresholds" ngay dưới bảng. Đề xuất: mỗi bộ dữ liệu có hai cột MCC, xóa đoạn ghi chú dưới bảng. B2 và SUP-LR dùng cùng ngưỡng đã khóa ở cả hai cột.

**EN**

**Table A. Selected test metrics, seed 42 for fitted and prompted arms.** MCC is shown under the registered and the retrospective threshold sets, with the cutoff in parentheses. The two sets differ only for B0 and B1; B2 and SUP-LR use their validation locks in both. B0, B1 and B2 test metrics were inspected before registration (Section 3.5). The F1 column uses the common 0.5 rule. ALL-0 always predicts negative, ALL-1 always predicts positive, and RAND(p) predicts positive with probability equal to the test prevalence. Dashes indicate that the export does not report the corresponding metric. *Source:* kit exports `table_A_metrics.csv` in `tables_prereg/` (registered) and `tables_corrected/` (retrospective) at commit bc4b745.

| Arm | Devign AUROC | Devign AUPRC | Devign MCC registered (τ) | Devign MCC retrospective (τ) | Devign F1 @ 0.5 | ReVeal AUROC | ReVeal AUPRC | ReVeal MCC registered (τ) | ReVeal MCC retrospective (τ) | ReVeal F1 @ 0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ALL-0 | — | — | — | — | 0.0000 | — | — | — | — | 0.0000 |
| ALL-1 | — | — | — | — | 0.6295 | — | — | — | — | 0.1837 |
| RAND(p) | — | — | — | — | 0.4594 | — | — | — | — | 0.1011 |
| B0 | 0.5405 | 0.5153 | 0.0292 (0.08) | 0.0922 (0.98) | 0.5042 | 0.5740 | 0.1260 | 0.0856 (0.44) | 0.0874 (0.30) | 0.2019 |
| B1 | 0.5335 | 0.5023 | 0.0641 (0.88) | 0.0788 (0.98) | 0.4943 | 0.5841 | 0.1238 | 0.0532 (0.74) | 0.0523 (0.63) | 0.1795 |
| B2 | 0.5305 | 0.4856 | 0.0597 (0.70) | 0.0597 (0.70) | 0.5592 | 0.5662 | 0.1221 | 0.0645 (0.12) | 0.0645 (0.12) | 0.1959 |
| SUP-LR | 0.6563 | 0.6332 | 0.2022 (0.35) | 0.2022 (0.35) | 0.5398 | 0.7433 | 0.2679 | 0.2396 (0.10) | 0.2396 (0.10) | 0.2186 |

**VI**

**Bảng A. Chỉ số kiểm thử của một số nhánh, seed 42 cho các mô hình.** MCC được ghi theo bộ ngưỡng đăng ký và bộ ngưỡng hồi cứu, ngưỡng nằm trong ngoặc. Hai bộ chỉ khác nhau ở B0 và B1; B2 và SUP-LR dùng ngưỡng đã khóa trên tập xác thực ở cả hai cột. Chỉ số kiểm thử của B0, B1 và B2 đã được xem trước khi đăng ký (Mục 3.5). Cột F1 dùng quy tắc chung 0,5. ALL-0 luôn dự đoán âm, ALL-1 luôn dự đoán dương, còn RAND(p) dự đoán dương với xác suất bằng tỷ lệ mẫu dương trên tập kiểm thử. Dấu gạch ngang chỉ những chỉ số mà bản xuất để trống. *Nguồn:* tệp `table_A_metrics.csv` của kit trong `tables_prereg/` (đăng ký) và `tables_corrected/` (hồi cứu) tại commit bc4b745.

(Bảng giống bản EN, đổi tên cột: "MCC Devign theo ngưỡng đăng ký (τ)", "MCC Devign theo ngưỡng hồi cứu (τ)"…, dấu thập phân là dấu phẩy.)

### 1b. Bảng B: thêm cột "đã xem trước khi đăng ký"

Đề xuất thêm một cột cuối, giá trị theo nhánh:

| Phép so | EN | VI |
|---|---|---|
| B2 − B0, B1 − B0 | Both arms | Cả hai nhánh |
| B2 − B2-rand, SUP-LR − B2 | B2 only | Chỉ B2 |
| B2-nolabel − B1, B2-labelonly − B1, B1 − B1-shuf | B1 only | Chỉ B1 |

Thêm vào chú thích Bảng B:

- **EN:** *Seen before registration* lists the arms whose test MCC and AUROC we had inspected before the OSF registration. Contrasts between two such arms are analyses of existing data. The retrospective thresholds were selected on validation after this exposure.
- **VI:** Cột *Đã xem trước khi đăng ký* ghi các nhánh mà nhóm đã xem MCC và AUROC trên tập kiểm thử trước khi đăng ký OSF. Phép so giữa hai nhánh như vậy là phân tích trên dữ liệu đã có. Bộ ngưỡng hồi cứu được chọn trên tập xác thực sau lần tiếp xúc này.

### 1c. Bảng C: ghi phần dự đoán B2-flip đã xem

Thêm vào chú thích Bảng C:

- **EN:** B2 test metrics were inspected before registration. Of the 2,732 Devign B2-flip predictions, 225 come from a pre-registration run whose raw labels we viewed; the remaining Devign and all ReVeal B2-flip and B2-rep predictions were produced after registration.
- **VI:** Chỉ số kiểm thử của B2 đã được xem trước khi đăng ký. Trong 2.732 dự đoán B2-flip trên Devign, 225 dự đoán lấy từ một lượt chạy trước đăng ký mà nhóm đã xem nhãn thô; các dự đoán B2-flip còn lại trên Devign, toàn bộ B2-flip trên ReVeal và B2-rep được tạo sau khi đăng ký.

### 1d. §3.5: thay đoạn mở đầu

Hiện tại: "We inspected Tier 1 test metrics on both benchmarks before registration. In run I-06 we also viewed raw B2-flip label outputs for 230 Devign test functions. …"

**EN**

Before registration we had inspected test MCC and AUROC for B0, B1 and B2 on both benchmarks, and the raw B2-flip labels for 230 Devign test functions (run I-06). The B2-flip run reported here reran 5 of those 230 and kept 225. The test runs of every other arm, the supervised baselines, the meta-models and the routing analysis took place after registration (B2-rand validation inference had begun before it). We therefore treat contrasts among B0, B1 and B2 as analyses of existing data, mark in Tables A–C which arms were seen, and report each threshold-dependent result under both the registered and the retrospective thresholds. [OSF registration](https://osf.io/fqgh2/) · [Exposure ledger](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

**VI**

Trước khi đăng ký, nhóm đã xem MCC và AUROC trên tập kiểm thử của B0, B1 và B2 ở cả hai bộ dữ liệu, cùng nhãn thô B2-flip của 230 hàm kiểm thử Devign (lượt I-06). Lượt B2-flip báo cáo trong bài chạy lại 5 trong 230 hàm này và giữ 225 hàm. Lượt chạy trên tập kiểm thử của mọi nhánh khác, các mốc có giám sát, các mô hình meta và phân tích định tuyến đều diễn ra sau khi đăng ký (lượt suy luận B2-rand trên tập xác thực đã bắt đầu trước đó). Vì vậy, các phép so giữa B0, B1 và B2 được xem là phân tích trên dữ liệu đã có; Bảng A–C ghi rõ nhánh nào đã được xem, và mọi kết quả phụ thuộc ngưỡng được báo theo cả bộ ngưỡng đăng ký lẫn bộ ngưỡng hồi cứu. [Đăng ký OSF](https://osf.io/fqgh2/) · [Bảng kê tiếp xúc](https://github.com/kazunguyen/GRACE-summary/blob/28405417703f24c594045074bdbe57b8c11a2d5e/preregistration_en.md#12-exposure-ledger--3-condition-audit-for-keep-vs-rerun)

### 1e. §4.1: thêm một câu sau đoạn đầu

- **EN:** Both B0 and B2 test metrics were inspected before registration, so this comparison is an analysis of existing data rather than a prospective test.
- **VI:** Chỉ số kiểm thử của cả B0 và B2 đã được xem trước khi đăng ký, nên phép so này là phân tích trên dữ liệu đã có, không phải kiểm định tiến cứu.

---

## Mục 2. Giới hạn phát biểu và làm rõ đóng góp

Góp ý của thầy: "Khi viết tiêu đề, tóm tắt và kết luận, các em giới hạn phát biểu ở checkpoint Qwen, cách dựng prompt và 2 bộ dữ liệu đã thử. Phần công trình liên quan nên làm rõ đóng góp của phép đảo nhãn có đối chứng chạy lặp và của việc tách chất lượng xếp hạng khỏi kết quả tại một ngưỡng." Thầy cũng gợi ý câu hỏi mở đầu: "Thêm đồ thị và ví dụ truy hồi có giúp mô hình xếp các hàm có lỗ hổng lên cao hơn không?"

### 2a. Tiêu đề

Hiện tại: "Does GRACE Generalize Beyond GPT-4? A Diagnostic Replication with an Open-Weight Code Model". Câu hỏi "Generalize Beyond GPT-4" rộng hơn những gì một checkpoint và hai bộ dữ liệu trả lời được.

Hai phương án (đề xuất phương án A):

- **A.** EN: *Do Program Graphs and Retrieved Examples Help an Open-Weight LLM Rank Vulnerable Functions? A Diagnostic Replication of GRACE on Devign and ReVeal* · VI: *Đồ thị chương trình và ví dụ truy hồi có giúp LLM trọng số mở xếp hạng hàm có lỗ hổng? Nghiên cứu tái lập có chẩn đoán GRACE trên Devign và ReVeal*
- **B.** EN: *A Diagnostic Replication of GRACE with Qwen3-Coder on Devign and ReVeal* · VI: *Tái lập có chẩn đoán GRACE với Qwen3-Coder trên Devign và ReVeal*

### 2b. Tóm tắt

**EN**

We replicate GRACE, which adds a textual program graph and a retrieved labeled example to a language-model prompt for function-level vulnerability detection. We use one open-weight checkpoint, Qwen3-Coder-30B-A3B-Instruct quantized to Q4_K_M, on the official Devign and ReVeal test sets (2,732 and 2,274 functions), and ask whether the graph and the example help the model rank vulnerable functions higher. Relative to the source-only prompt, the full prompt changed AUROC by −0.0100 (95% CI [−0.0280, 0.0078]) on Devign and −0.0079 ([−0.0357, 0.0183]) on ReVeal; both intervals exclude a gain of 0.02. The MCC conclusion depends on the threshold set: under the registered thresholds the Devign interval still allows a gain of 0.03, while under the retrospective thresholds neither interval does. The model nonetheless responds to the example label. With the example code fixed, flipping only its label changed 20.28% of Devign and 10.69% of ReVeal predictions at the locked B2 thresholds, while repeating the identical prompt changed none of 5,006 predictions. Logistic regression on frozen CodeT5 embeddings exceeded the full prompt by 0.1425 MCC on Devign and 0.1752 on ReVeal (only the ReVeal estimate exceeds the 0.15 margin), and at a shared threshold the intervals for adding the prompt’s score to a supervised meta-model excluded a gain of 0.02 MCC. We inspected B0, B1 and B2 test metrics before registering the study and report those comparisons as analyses of existing data. The findings apply to this checkpoint, prompt construction and pair of benchmarks.

**VI**

Nghiên cứu tái lập GRACE, phương pháp thêm đồ thị chương trình dạng văn bản và một ví dụ có nhãn được truy hồi vào prompt của mô hình ngôn ngữ để phát hiện lỗ hổng ở cấp hàm. Chúng tôi dùng một checkpoint trọng số mở, Qwen3-Coder-30B-A3B-Instruct lượng tử hóa Q4_K_M, trên tập kiểm thử chính thức của Devign và ReVeal (2.732 và 2.274 hàm), và đặt câu hỏi: đồ thị và ví dụ có giúp mô hình xếp các hàm có lỗ hổng lên cao hơn không. So với prompt chỉ có mã nguồn, prompt đầy đủ làm AUROC thay đổi −0,0100 (KTC 95% [−0,0280; 0,0078]) trên Devign và −0,0079 ([−0,0357; 0,0183]) trên ReVeal; cả hai khoảng đều loại trừ mức tăng 0,02. Kết luận về MCC phụ thuộc bộ ngưỡng: với ngưỡng đăng ký, khoảng của Devign vẫn cho phép mức tăng 0,03, còn với ngưỡng hồi cứu thì cả hai khoảng đều loại trừ mức này. Dù vậy, mô hình phản ứng với nhãn của ví dụ. Khi giữ nguyên mã của ví dụ và chỉ đảo nhãn, 20,28% dự đoán trên Devign và 10,69% trên ReVeal thay đổi tại ngưỡng B2 đã khóa, trong khi chạy lặp cùng một prompt không đổi dự đoán nào trong 5.006 hàm. Hồi quy logistic trên biểu diễn CodeT5 đóng băng cao hơn prompt đầy đủ 0,1425 MCC trên Devign và 0,1752 trên ReVeal (chỉ ReVeal vượt biên 0,15); tại ngưỡng chung, khoảng tin cậy của việc thêm điểm prompt vào mô hình meta có giám sát loại trừ mức tăng 0,02 MCC. Nhóm đã xem chỉ số kiểm thử của B0, B1 và B2 trước khi đăng ký nghiên cứu, nên các phép so này được báo cáo là phân tích trên dữ liệu đã có. Các kết luận chỉ áp dụng cho checkpoint, cách dựng prompt và hai bộ dữ liệu này.

### 2c. Giới thiệu, đoạn cuối (đóng góp)

Hiện tại: "We report paired confidence intervals on the full Devign and ReVeal test splits, isolate the effects of graph context and examples, and compare the prompt variants with supervised baselines. The reproducibility artifacts retain both the registered and retrospectively corrected thresholds."

**EN**

The paper makes three contributions. First, it replicates the GRACE prompt on an open-weight checkpoint with a recorded configuration and reports paired cluster-bootstrap intervals on the full Devign and ReVeal test splits. Second, it isolates the example label: a flip intervention keeps the target and example code fixed, and a repeated run of the identical prompt measures how much predictions change without any intervention. Third, it reports ranking quality (AUROC) separately from decisions at a stated cutoff (MCC and positive prediction rate), so that a prompt that makes the model predict vulnerability more often is not mistaken for one that discriminates better. The artifacts keep both the registered and the retrospective thresholds and rebuild every table from the stored scores.

**VI**

Bài báo có ba đóng góp. Thứ nhất, tái lập prompt GRACE trên một checkpoint trọng số mở có cấu hình được ghi lại, và báo cáo khoảng tin cậy bootstrap ghép cặp theo cụm trên toàn bộ tập kiểm thử chính thức của Devign và ReVeal. Thứ hai, tách riêng tác động của nhãn ví dụ: phép đảo nhãn giữ nguyên mã của hàm đích và của ví dụ, còn lượt chạy lặp cùng một prompt đo mức dự đoán tự thay đổi khi không có can thiệp nào. Thứ ba, báo cáo chất lượng xếp hạng (AUROC) tách khỏi quyết định tại một ngưỡng cụ thể (MCC và tỷ lệ dự đoán dương), để một prompt chỉ khiến mô hình đoán "có lỗ hổng" thường xuyên hơn không bị hiểu nhầm là phân biệt tốt hơn. Bộ artifact giữ cả ngưỡng đăng ký lẫn ngưỡng hồi cứu và dựng lại mọi bảng từ điểm đã lưu.

### 2d. Công trình liên quan (§2), thay đoạn 2 và 3

Đoạn 1 (Devign, ReVeal, GRACE, Kaniewski et al.) giữ nguyên.

**EN, paragraph 2**

Work on in-context learning has asked whether demonstration labels matter. [Min et al.](https://aclanthology.org/2022.emnlp-main.759/) found that replacing gold labels with random ones barely changed accuracy on many classification tasks, whereas [Wei et al.](https://arxiv.org/abs/2303.03846) found that larger models can follow flipped labels against their prior knowledge. These studies did not cover vulnerability detection, and a flip effect is hard to interpret without knowing how much predictions change when nothing is changed. We flip only the label of the retrieved example, keep its code fixed, and compare the resulting change rate with a repeated run of the identical prompt at the same locked cutoff (Section 4.2). [Ding et al.](https://arxiv.org/abs/2403.18624) document label noise and overlap across benchmark splits. We report results on the official splits and repeat the main comparison after filtering out test functions that overlap with training code.

**EN, paragraph 3**

Vulnerability detectors are often compared by F1 or accuracy at a single cutoff. Such a number mixes how well the scores rank vulnerable functions above others with how often the model predicts vulnerability. On a benchmark where many functions are labeled vulnerable, a prompt that raises the positive prediction rate can raise F1 without improving ranking; on Devign, always predicting vulnerable reaches F1 0.6295. We therefore report AUROC next to MCC and the positive prediction rate at stated cutoffs (Section 4.4). Frozen [CodeT5](https://aclanthology.org/2021.emnlp-main.685/) embeddings and static code metrics give us two ways to build supervised baselines. When the LLM is available as a second predictor, a router must decide whether to query it before seeing its score. We count how often the queried model corrects a baseline error and how often it replaces a correct baseline prediction with an error.

**VI, đoạn 2**

Các nghiên cứu về học trong ngữ cảnh đã đặt câu hỏi nhãn của ví dụ có quan trọng không. [Min và cộng sự](https://aclanthology.org/2022.emnlp-main.759/) nhận thấy thay nhãn đúng bằng nhãn ngẫu nhiên hầu như không làm đổi độ chính xác trên nhiều tác vụ phân loại, trong khi [Wei và cộng sự](https://arxiv.org/abs/2303.03846) nhận thấy các mô hình lớn hơn có thể làm theo nhãn bị đảo, ngược với tri thức sẵn có. Các nghiên cứu này không xét bài toán phát hiện lỗ hổng, và tác động của việc đảo nhãn khó diễn giải nếu không biết dự đoán tự thay đổi bao nhiêu khi không đổi gì. Chúng tôi chỉ đảo nhãn của ví dụ truy hồi, giữ nguyên mã của ví dụ, rồi so tỷ lệ thay đổi với một lượt chạy lặp cùng prompt tại cùng ngưỡng đã khóa (Mục 4.2). [Ding và cộng sự](https://arxiv.org/abs/2403.18624) ghi nhận nhiễu nhãn và hiện tượng trùng lặp giữa các tập của benchmark. Chúng tôi báo cáo kết quả trên cách chia chính thức và lặp lại phép so chính sau khi loại các hàm kiểm thử trùng với mã huấn luyện.

**VI, đoạn 3**

Các bộ phát hiện lỗ hổng thường được so bằng F1 hoặc độ chính xác tại một ngưỡng. Một con số như vậy gộp hai yếu tố: điểm số xếp các hàm có lỗ hổng lên trên tốt đến đâu, và mô hình đoán "có lỗ hổng" thường xuyên đến đâu. Trên benchmark có nhiều hàm mang nhãn lỗ hổng, một prompt làm tăng tỷ lệ dự đoán dương có thể làm tăng F1 mà không cải thiện xếp hạng; trên Devign, luôn đoán có lỗ hổng đã đạt F1 0,6295. Vì vậy chúng tôi báo AUROC cạnh MCC và tỷ lệ dự đoán dương tại các ngưỡng được nêu rõ (Mục 4.4). Biểu diễn [CodeT5](https://aclanthology.org/2021.emnlp-main.685/) đóng băng và các chỉ số mã tĩnh cho hai cách xây dựng mốc có giám sát. Khi có LLM làm bộ dự đoán thứ hai, bộ định tuyến phải quyết định có truy vấn hay không trước khi thấy điểm của nó. Chúng tôi đếm số lần mô hình được truy vấn sửa một lỗi của mô hình nền và số lần nó biến một dự đoán đúng thành sai.

**Tài liệu tham khảo cần thêm** (cần kiểm lại thông tin trước khi nộp, như đã làm với Kaniewski et al.):

8. Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., and Ma, T. (2023). Larger language models do in-context learning differently. [Preprint](https://arxiv.org/abs/2303.03846)

### 2e. Kết luận (§7)

**EN**

With quantized Qwen3-Coder-30B-A3B-Instruct on Devign and ReVeal, adding a program graph and a retrieved example to the source-only prompt did not improve ranking by the 0.02 AUROC margin; the paired intervals exclude that gain on both test sets. The same model changed about one in five Devign predictions and one in ten ReVeal predictions when only the example label was flipped, and none when the prompt was repeated. The full prompt thus shifts decisions in response to the example label without a matching gain in discrimination. The Devign MCC conclusion depends on the threshold set. A supervised classifier on frozen embeddings stayed well ahead, and adding the prompt’s score to a supervised meta-model did not reach a 0.02 MCC gain at a shared cutoff. These conclusions cover one checkpoint, one prompt construction and two benchmarks whose B0–B2 test metrics we saw before registration; other models, prompt budgets and datasets need their own tests. The protocol and analysis artifacts are available in the [OSF registration](https://osf.io/fqgh2/) and the [project repository](https://github.com/kazunguyen/GRACE-summary).

**VI**

Với Qwen3-Coder-30B-A3B-Instruct lượng tử hóa trên Devign và ReVeal, việc thêm đồ thị chương trình và ví dụ truy hồi vào prompt chỉ có mã nguồn không cải thiện xếp hạng tới biên 0,02 AUROC; khoảng tin cậy ghép cặp loại trừ mức tăng này trên cả hai tập kiểm thử. Cùng mô hình đó đổi khoảng một phần năm dự đoán trên Devign và một phần mười trên ReVeal khi chỉ đảo nhãn của ví dụ, và không đổi dự đoán nào khi chạy lặp prompt. Như vậy, prompt đầy đủ làm thay đổi quyết định theo nhãn của ví dụ mà không kèm mức tăng tương ứng về khả năng phân biệt. Kết luận về MCC trên Devign phụ thuộc vào bộ ngưỡng. Bộ phân loại có giám sát trên biểu diễn đóng băng vẫn vượt xa, và thêm điểm prompt vào mô hình meta có giám sát không đạt mức tăng 0,02 MCC tại ngưỡng chung. Các kết luận này chỉ áp dụng cho một checkpoint, một cách dựng prompt và hai bộ dữ liệu mà nhóm đã xem chỉ số kiểm thử B0–B2 trước khi đăng ký; mô hình, ngân sách prompt và bộ dữ liệu khác cần được kiểm tra riêng. Giao thức và artifact phân tích có tại [đăng ký OSF](https://osf.io/fqgh2/) và [repo của dự án](https://github.com/kazunguyen/GRACE-summary).

---

## Kiểm tra số liệu dùng trong file này

| Số | Nguồn |
|---|---|
| MCC B0/B1 theo hai bộ ngưỡng, B2, SUP-LR | `evidence/tables_prereg/` và `tables_corrected/table_A_metrics.csv`, cột `mcc@tau`, `tau*`; đã đối chiếu lại ngày 30/11 |
| ΔAUROC B2 − B0, đảo nhãn 20,28% / 10,69%, chạy lặp 0/5.006 | Bảng B, Bảng C hiện có trong bản thảo (sổ PA1) |
| SUP-LR − B2 0,1425 / 0,1752 MCC (SUP-LR fit lại trên kho đã làm sạch, 01/12) | Bảng B; `reproduction/donor_sup_20261201/pa1_donor_sup/contrasts.csv` |
| Bảng D, ngưỡng chung | `evidence/h52_shared_threshold.json` (B2 chuẩn) |
| F1 ALL-1 Devign 0,6295 | Bảng A |
| 230 nhãn thô I-06, I-10 chạy lại 5 và giữ 225 | `Runs-management/RUNS.md`, dòng I-06 và I-10 |
| Bảng kê tiếp xúc | `preregistration_en.md` §1.2; cột `exposure_status` của `table_B_contrasts.csv` |
