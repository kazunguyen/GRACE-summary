# Bản thảo v2 (nháp, 07/12/2026): thay đổi so với v1 và các điểm chờ duyệt

`paper_draft_v2.md` (EN) và `paper_draft_v2_vi.md` (VI) dựng từ `paper_draft_v1.md` / `_vi.md` (commit `d9a5957`), áp các mục của [`de_xuat_sua_ban_thao_20261130.md`](de_xuat_sua_ban_thao_20261130.md) theo góp ý của thầy ngày 30/11. v1 giữ nguyên để so sánh. Trạng thái: **Dũng đã duyệt ngày 07/12; chờ thầy duyệt**.

## Thay đổi

| Vị trí | Thay đổi | Mục đề xuất / góp ý của thầy |
|---|---|---|
| Tiêu đề | Phương án A: "Do Program Graphs and Retrieved Examples Help an Open-Weight LLM Rank Vulnerable Functions? A Diagnostic Replication of GRACE on Devign and ReVeal" | 2a; ý 1: giới hạn phát biểu |
| Tóm tắt | Viết lại quanh câu hỏi "đồ thị và ví dụ có giúp xếp hạng cao hơn không", nêu rõ checkpoint, kết quả đã xem trước đăng ký, giới hạn phạm vi | 2b; ý 1 |
| Giới thiệu, đoạn cuối | Ba đóng góp: tái lập có cấu hình ghi lại; đảo nhãn có đối chứng chạy lặp; tách AUROC khỏi quyết định tại ngưỡng | 2c; ý 1 |
| §2 đoạn 2–3 | Viết lại công trình liên quan: Min et al., Wei et al. (thêm tài liệu 8), Ding et al.; vì sao cần tách xếp hạng khỏi ngưỡng | 2d; ý 1 |
| §3.5 đoạn đầu | Ghi rõ những gì đã xem trước khi đăng ký OSF (B0, B1, B2; 230 nhãn thô B2-flip Devign) | 1d; ý 1 |
| §4.1 | Thêm câu: B2 − B0 là phân tích trên dữ liệu đã có | 1e |
| Bảng A | Hai cột MCC (ngưỡng đăng ký, ngưỡng hồi cứu) cho mỗi bộ; bỏ đoạn ghi chú dưới bảng. SUP-LR có hai dòng: fit đã đăng ký và fit lại | 1a; ý 1 |
| Bảng B | Thêm cột "Đã xem trước khi đăng ký"; SUP-LR − B2 có hai dòng: fit đã đăng ký (+0,1593 / +0,1939) và fit lại (+0,1534 / +0,1771) | 1b; ý 1 |
| Bảng C | Chú thích phần dự đoán B2-flip đã xem (225/2.732 trên Devign) | 1c |
| §3.5 bảng sai lệch, §4.5 | Báo cáo bản fit SUP-LR đã đăng ký cạnh bản fit lại; dải 0,1425–0,1593 của bốn cách fit trên Devign | Ý 1, gạch đầu dòng 3 (số 0,1593 / 0,1939) |
| §4.6 | Thêm câu: H6.1 kiểm ở giai đoạn sau | Ý 2, chấm mù 30 ca |
| §4.7 (mới) | Mục thăm dò ngắn: LAVE (LLM-Augmented Vulnerability Evaluator) so với PQVE (Pre-Query Vulnerability Estimator), số của báo cáo 28/11 (14 lượt gọi Qwen, 149 cột, phạt tích tương tác ×10), Bảng E; kèm đối chứng 47 cột (bỏ 102 tích tương tác) và độ nhạy khi phạt đều; nêu bốn lý do chỉ là thăm dò. Không dùng tên nội bộ Ext20 | Ý 3 của thầy (Ext20 28/11, đối chứng 47/149); tin 01/12; góp ý của Dũng 07/12 |
| §7 Kết luận | Viết lại, giới hạn ở một checkpoint, một cách dựng prompt, hai bộ dữ liệu | 2e; ý 1 |

Không đổi: Step 6 với B2 chuẩn (Bảng D, §4.5, phụ lục C; đã cập nhật từ 30/11), Bảng C theo ngưỡng B2 đã khóa, Hình 1 (vẽ bằng bản fit lại).

## Đã thống nhất với Dũng (07/12)

1. **SUP-LR:** giữ như v2. Tóm tắt nêu bản fit đã đăng ký trước (0,1593 / 0,1939), bản fit lại (donor bank, tol 1e-8: 0,1534 / 0,1771) để trong ngoặc.
2. **Tiêu đề:** phương án A.
3. **Mở rộng:** thêm mục thăm dò ngắn §4.7 với tên LAVE và PQVE, không dùng tên Ext20. Phần kiểm định trên PrimeVul và Gemma 4 để riêng theo bản sửa đổi OSF.
4. **Phụ lục C2 / B1-H2 / v5:** giữ như v2, không đưa vào bài.
5. **Wei et al. (2023):** Dũng đã kiểm metadata trên arXiv 2303.03846. Tên bài đúng, đủ 11 tác giả, nội dung trích ở §2 khớp bài gốc.

## Chờ thầy duyệt

- Toàn bộ v2, gồm năm điểm trên.
- §4.7 dùng số của báo cáo 28/11 (phạt tích tương tác ×10), là cấu hình thầy đã xem. Bản phạt đều được ghi làm độ nhạy. Bản đóng băng cho PrimeVul dùng phạt đều (bản sửa đổi OSF, §3).

## Dựng lại

`paper_draft_v2*.md` được dựng bằng script từ v1 và file đề xuất; mọi số trong v2 đều có trong v1, file đề xuất, `evidence/tables_prereg/table_A_metrics.csv`, sổ PA1 (`reproduction/evidence_20261130/pa1_canonical/contrasts.csv`) hoặc `reproduction/donor_sup_tol1e8_20261207/`.

## Bản v2.1 của thầy (10/12/2026) và việc tiếp theo

Thầy đồng ý hoàn thiện bài tạp chí dựa trên v2 và gửi bản Word v2.1 (Anh và Việt) trong bộ công cụ `GRACE_bo_thuc_nghiem_cho_Hieu.zip`. Từ nay bản gốc là `paper_draft_v2_1.md` / `paper_draft_v2_1_vi.md`. Bản Word gốc của thầy lưu ở `word/*_thay.docx`; hình quy trình mới ở `figures/protocol_*.png`. Bản v2 giữ nguyên để so sánh.

**Thầy đã sửa trong v2.1:**
- §3.3: nêu SUP-LR đã đăng ký (train đầy đủ, tol 10⁻⁴) trước, bản fit lại (kho sạch, tol 10⁻⁸) sau.
- §4.2: tách tiêu chí phục hồi 80% đã đăng ký khỏi phép kiểm tương đương bổ sung sau.
- §4.4, §4.5: ΔAUROC và ΔMCC tại ngưỡng chung, và tại ngưỡng riêng của từng mô hình.
- §4.7, Bảng E: số pen1 lượt 01/12 (SUP tol 10⁻⁴); vai trò của tương tác đọc từ phép so 149 với 47.
- Phụ lục C: đối chứng ALL-0 trên cùng các hàm được định tuyến.
- Phụ lục E: độ nhạy pen10, lấy từ HEAD `536427e` (thay số 28/11 trong v2).
- Hình quy trình thay khối mermaid; link hình dùng đường dẫn tương đối.

**Hiếu thêm ngày 10/12:**
- Phụ lục B có một đoạn B3v2 (thăm dò):
  - cách tạo cặp Devign theo commit sửa lỗi; cặp ReVeal chỉ dựa trên độ tương đồng;
  - hai người duyệt do AI mô phỏng; bộ lọc độ dài;
  - ngưỡng nằm ở biên lưới;
  - so với B2: ΔAUROC và ΔMCC, tỷ lệ dự đoán dương, tỷ lệ đổi dự đoán khi đảo nhãn.

  Nguồn: `GRACE/B3v2/evidence/b3_deltas.json` tại `final-v4`.

**Còn lại** (kế hoạch `lave-vulnerability-detection/docs/plans/2026-12-10_plan_chay-thuc-nghiem-va-hoan-thien-bai.md`, GĐ 7):
- ~~P4~~ **Xong 10/12:** chạy gói tái lập từ commit sạch với scikit-learn 1.5.2. Lượt chính đạt 27/27. Bảng E khớp (sai lệch 3,26e-16) và trùng byte. Bảng độ nhạy chạy xong. Chi tiết ở [`reproduction/evidence_20261210_clean/`](../reproduction/evidence_20261210_clean/README.md).
- P6: viết mục E1 và E2 khi có kết quả.
- P7: bản v3, chọn tạp chí và áp mẫu.
