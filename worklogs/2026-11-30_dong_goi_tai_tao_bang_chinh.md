# Đóng gói tái tạo các bảng chính từ điểm đã lưu (30/11/2026)

Thực hiện sản phẩm thứ hai trong góp ý của thầy ngày 30/11: gói mã và dữ liệu, kèm hướng dẫn tái tạo các bảng chính từ điểm đã lưu. Nhánh `docs/phase1-consolidation-20261125`. Không chạy inference, không dùng GPU.

## Đã làm

- **Đồng bộ code:**
  - Fetch lúc sáng: merge `origin/main` `f759564` (Dũng công bố records validation và records test đã bỏ nhãn). Không có xung đột.
  - Kiểm sau merge: B2 validation và test trùng điểm B2 chuẩn từng mẫu. File `runs/final/devign/validation/B2/42/records.jsonl` cũ trên máy này (bản 03/11, lệch 28 dòng donor) đã được thay. 3 bộ test bắt buộc 37/37 đạt.
  - Fetch lại trước khi đóng gói: không có commit mới.
  - Nhánh `origin/codex/ext20-source-links-20261126` (mã Ext20) chưa merge, vì Ext20 làm sau mốc duyệt nội bộ theo góp ý của thầy.
- **Gói `reproduction/`:**
  - `reproduce_main_tables.py`: chạy 5 bước, mỗi bước một tiến trình riêng, ghi log và báo cáo PASS/FAIL.
    1. *inputs*: kiểm hash kit v1.2, 30 file nguồn test và 30 file records validation đã commit, so với `runs/final/source_inventory.json`.
    2. *import*: chuẩn hóa records test bằng `import_records.py` của kit, ghép records validation, rồi so 60 file `records.jsonl` với inventory.
    3. *tables*: chạy `evaluate_final` của kit cho Bảng A/B/C với hai bộ ngưỡng, so từng byte với `[Official]-Paper/evidence/tables_*/`.
    4. *step6*: chạy Step 6 với B2 chuẩn qua `rerun_step6_canonical_b2.py` (không sửa script, chỉ đổi thư mục ghi), so với lượt chạy ngày 25/11 đã commit.
    5. *pa1*: dựng lại sổ PA1 bản 11/11 làm đối chứng, rồi dựng bản dùng Step 6 với B2 chuẩn và liệt kê từng ô thay đổi.
  - `_step6_canonical.py`, `_pa1_canonical.py`: hai script bọc. Bản PA1 chỉ thay hàm nạp điểm P_pre/P_post; mọi đầu vào và đoạn mã khác của `recompute.py` giữ nguyên.
  - `requirements.txt`: numpy 2.1.3, scipy 1.15.3, scikit-learn 1.5.2, PyYAML 6.0.2, matplotlib 3.10.1. Đã kiểm với Python 3.12.4 trên Windows 11.
  - `README.md`: phạm vi, đầu vào, cách chạy, thời gian, lưu ý.
  - Cách chạy: `pip install -r reproduction/requirements.txt` rồi `python reproduction/reproduce_main_tables.py`. Kết quả ghi vào `runs/reproduce/`.

- Ghi mục 30/11 vào `CHANGES_AFTER_PREREG.md`: sổ PA1 tính lại với Step 6 B2 chuẩn.

## Kết quả

Lượt chạy đầy đủ trên máy Windows 11, Python 3.12.4, tổng 50 phút: **đạt 27/27 phép kiểm**. Báo cáo: [`reproduction/evidence_20261130/REPRODUCTION_REPORT.md`](../reproduction/evidence_20261130/REPRODUCTION_REPORT.md).

| Bước | Kết quả |
|---|---|
| Đầu vào | Hash kit v1.2 khớp; 30/30 nguồn test và 30/30 records validation khớp inventory |
| Nhập records | 60/60 file `records.jsonl` khớp `records_sha256` của inventory |
| Bảng A/B/C, ngưỡng đăng ký | 3/3 CSV trùng byte với `[Official]-Paper/evidence/tables_prereg/` (15,5 phút) |
| Bảng A/B/C, ngưỡng hiệu chỉnh | 3/3 CSV trùng byte với `[Official]-Paper/evidence/tables_corrected/` (17,5 phút) |
| Step 6 với B2 chuẩn | `complementarity_step6.json` và 2 joined CSV của mỗi dataset trùng lượt 25/11 (14,5 phút). Bảng D: Devign ΔMCC −0,0016 [−0,0107; 0,0075], ReVeal −0,0078 [−0,0169; −0,0010]. Số ca sửa lỗi Devign 400 ≤ phân vị 95 là 464,0; ReVeal 164 ≤ 173,3 |
| Sổ PA1 đối chứng | `contrasts.csv` và `sensitivity.csv` trùng byte sổ 11/11 |
| Sổ PA1 với Step 6 B2 chuẩn | Cùng 132 dòng; chỉ đổi 18 ô của dòng P-PRE/P-POST Devign; `sensitivity.csv` không đổi; không phán quyết nào đổi |

Lưu vào git: báo cáo lượt chạy, sổ PA1 bản B2 chuẩn và danh sách ô thay đổi, trong `reproduction/evidence_20261130/`.

## Lưu ý

- **Records gốc dùng CRLF.** Các file `records.jsonl` do lượt nhập ngày 13/11 sinh ra trên Windows có kết thúc dòng CRLF, kể cả bản trong git; hash trong inventory là hash của bản CRLF. Script chấp nhận cả bản LF lẫn CRLF, vì nội dung giống nhau.
- **Một số nguồn validation chỉ có trên máy Dũng.** 17 file nguồn validation trong inventory (đường dẫn `../GRACE-summary-baseline-unified/...` và một số thư mục `output/`) không có trong git. Gói dùng records validation đã commit ngày 29/11, trùng hash với inventory. Ngưỡng là các file đã khóa, nên bước bảng không cần validation.
- **Records công khai không dùng được ở đây.** `runs/public_redacted/` đã bỏ nhãn nên không dựng được bảng; gói đọc records nguồn có nhãn trong git.
- **Bảng C trong bài khác Bảng C của kit.** Kit dùng ngưỡng 0,5. Bài dùng `sensitivity.csv` của sổ PA1, dòng `mode = locked_B2`, ngưỡng B2 đã khóa: Devign τ = 0,70, ReVeal τ = 0,12.
- **Ảnh hưởng của B2 chuẩn lên sổ PA1.** Chỉ đổi các dòng P_pre/P_post của Devign, tính tại ngưỡng riêng của từng mô hình:
  - MCC full: −0,0015 [−0,0122; 0,0093] thành −0,0039 [−0,0149; 0,0073]; McNemar p thành 0,78.
  - AUROC full: −0,0016 thành −0,0015.
  - Không phán quyết nào đổi; các p Holm khác giữ nguyên.
  - Bản thảo chỉ trích số ReVeal của nhóm này (cận trên 0,0260), và số ReVeal không đổi. Vì vậy phần cần sửa trong bài vẫn là Bảng D, §4.5 và phụ lục định tuyến như thầy đã nêu.
- Hình trong bài được vẽ bằng notebook `[Official]-Paper/figures/generating-figures/generate_figures_wsl.ipynb`; gói chỉ sinh hình mặc định của kit và không so phần hình.

## Còn cần

- Teammate chạy lại gói trên một máy khác (WSL hoặc Linux) để xác nhận độc lập.
- Sau khi cập nhật số trong bản thảo: ghi commit cố định của gói vào chú thích từng bảng, theo yêu cầu của thầy.
- Bổ sung vào gói khi có: mã SRC-34 và lượt chạy Ext20 ngày 28/11 (phần Dũng); phép đối chứng 47 với 149 đặc trưng nếu làm.

## Cập nhật số Step 6 trong bản thảo (cùng ngày, sau khi đóng gói)

Theo góp ý của thầy ngày 30/11 (mục 2): dùng Step 6 với B2 chuẩn làm số chính, cập nhật đồng thời hai bản ngôn ngữ, Bảng D, §4.5 và phụ lục định tuyến; H5.3 dùng phân vị 95%.

- `[Official]-Paper/paper_draft_v1.md` và `paper_draft_v1_vi.md`, sửa giống nhau ở hai bản:
  - Bảng D, dòng Devign: MCC P_post 0,2858 → 0,2850; ΔMCC −0,0008 [−0,0095; 0,0080] → −0,0016 [−0,0107; 0,0075]. ReVeal giữ nguyên.
  - §4.5: số ca sửa/gây thêm lỗi trên Devign 397/718 → 400/716; mốc so sánh đổi từ phân vị 97,5 (465,05; 176,15) sang phân vị 95 theo bản đăng ký (464,0; 173,3), thêm câu kết luận số ca sửa không vượt mốc; oracle trên Devign 77,16% → 77,27%; ΔBA định tuyến theo lợi ích so với ngẫu nhiên ở ngân sách 10% +0,0204 [0,0138; 0,0270] → +0,0195 [0,0129; 0,0262].
  - Phụ lục C, Devign: 10% BA 0,6482 → 0,6475, BA ngẫu nhiên 0,6279 → 0,6280, sửa/gây lỗi 55/25 → 54/26; 25% BA ngẫu nhiên 0,6104 → 0,6109, sửa/gây lỗi 128/97 → 127/96; mức 5% không đổi.
  - §3.5, bảng sai lệch: thêm dòng "Step 6 B2 scores" về việc chạy lại Step 6 và việc dùng phân vị 95.
  - Mục nguồn: thay link báo cáo metric 12/11 (số cũ) bằng lượt chạy lại Step 6 và `CHANGES_AFTER_PREREG.md` tại commit `bc4b745`; ghi chiều lấy hiệu và ngưỡng của Bảng D, sửa/gây lỗi, định tuyến; thêm link gói tái tạo.
- `[Official]-Paper/evidence/h52_shared_threshold.json`: sinh lại từ `rerun_summary.json` của lượt Step 6 với B2 chuẩn; ghi nguồn, bản bị thay thế và hash đầu vào mới.
- Mọi số mới lấy từ `STEP6_supervised_anchors/runs/complementarity_step6/step6_lock_64fb2c99d904_rerun_canonical_b2_20261125/`, là kết quả gói tái tạo đã dựng lại trùng byte.

## Chú thích nguồn cho Bảng A–C và thống nhất B1-full

- Chú thích Bảng A, B, C ở cả hai bản có thêm chiều lấy hiệu, ngưỡng và tệp nguồn tại commit `bc4b745`:
  - Bảng A: `tables_corrected/table_A_metrics.csv` (cột `auroc`, `auprc`, `mcc@tau` kèm `tau*`, `f1@0.5`); giá trị B0/B1 theo ngưỡng đăng ký lấy từ `tables_prereg/`.
  - Bảng B: Δ là nhánh thứ nhất trừ nhánh thứ hai theo cột phép so; sổ PA1 lưu `arm_b − arm_a`. p Holm lấy cột `mcnemar_p_holm_available_*`, họ 22 phép so MCC (11 mỗi bộ dữ liệu) trong từng bộ ngưỡng. Nguồn: `contrasts.csv` của sổ PA1, phân vùng `full`, seed 42.
  - Bảng C: ngưỡng B2 đã khóa, B2-flip và B2-rep kế thừa. Nguồn: `sensitivity.csv` của sổ PA1, mode `locked_B2`. Ghi rõ `table_C_sensitivity.csv` của kit dùng 0,5 nên cho số khác.
- B1-full: §4.3 và §6 không còn viết "lịch sử sửa trình dựng prompt giới hạn…". Thay bằng nội dung khớp §3.5: lượt kiểm thử dùng trình dựng đã sửa, khớp prompt xác thực; vì sửa sau khi tiếp xúc tập kiểm thử nên phép so chỉ báo ở mức mô tả, không kèm khoảng tin cậy.
- Đã kiểm cột Holm và họ 22 phép trực tiếp trên `contrasts.csv`, ví dụ B2 − B0 Devign theo ngưỡng đăng ký: p thô 0,0070, Holm 0,0633, khớp Bảng B.

## Bản nháp đề xuất cho các ý còn lại của mục 1–2 (chưa sửa bản thảo)

Các ý này đổi cách viết của bài nên **chưa sửa thẳng** `paper_draft_v1*.md`. Đã soạn sẵn đoạn đề xuất tiếng Anh và tiếng Việt trong [`[Official]-Paper/de_xuat_sua_ban_thao_20261130.md`](../%5BOfficial%5D-Paper/de_xuat_sua_ban_thao_20261130.md) để Dũng duyệt từng mục rồi chép vào:

- **1a. Bảng A:** hai cột MCC (ngưỡng đăng ký, ngưỡng hồi cứu) cho mỗi bộ dữ liệu, bỏ đoạn ghi chú dưới bảng.
- **1b. Bảng B:** thêm cột "đã xem trước khi đăng ký": cả hai nhánh, chỉ B2 hoặc chỉ B1.
- **1c. Bảng C:** ghi rõ 225/2.732 dự đoán B2-flip Devign lấy từ lượt I-06 trước đăng ký (đã xem nhãn thô).
- **1d. Đoạn mở đầu §3.5:** liệt kê chính xác những gì đã xem trước đăng ký.
- **1e. §4.1:** thêm một câu nói B2 − B0 là phân tích trên dữ liệu đã có.
- **2a. Tiêu đề:** hai phương án, đề xuất phương án A dạng câu hỏi xếp hạng theo gợi ý của thầy.
- **2b. Tóm tắt:** viết lại, thêm câu giới hạn phạm vi và câu về mức tiếp xúc trước đăng ký, đưa kết quả đảo nhãn có đối chứng chạy lặp lên làm trọng tâm.
- **2c. Đoạn đóng góp ở §1:** ba đóng góp, gồm tái lập, tách nhãn ví dụ bằng đối chứng chạy lặp, tách xếp hạng khỏi kết quả tại ngưỡng.
- **2d. §2, đoạn 2 và 3:** đặt phép đảo nhãn cạnh Min et al. và Wei et al. (2023), và giải thích vì sao tách AUROC khỏi F1/MCC tại ngưỡng.
- **2e. §7:** viết lại theo thông điệp thầy muốn khi bảo vệ.

Phát hiện khi soạn: lượt B2-flip I-10 dùng trong bài giữ lại 225 trong 230 dự đoán test Devign của lượt I-06 trước đăng ký (đã xem nhãn thô), chỉ chạy lại 5. Bản thảo hiện mới ghi "đã xem 230 nhãn thô", chưa nói phần lớn số đó vẫn nằm trong kết quả. Mục 1c và 1d sửa điểm này. Nguồn: `Runs-management/RUNS.md`, dòng I-06 và I-10.

Lưu ý khi duyệt:
- Trích dẫn mới Wei et al. (2023), arXiv 2303.03846, cần kiểm lại thông tin trước khi nộp.
- Đoạn đề xuất không thêm số mới; bảng cuối file đề xuất ghi nguồn của từng số.

Còn cần:
- Dũng duyệt file đề xuất rồi đưa vào hai bản thảo.
- Phần Ext20 (thăm dò) và phụ lục C2, B1-H2, v5, cũng thuộc phần Dũng.
