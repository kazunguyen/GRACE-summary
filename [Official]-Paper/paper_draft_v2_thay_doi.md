# Bản thảo v2 (nháp, 07/12/2026): thay đổi so với v1 và các điểm chờ duyệt

`paper_draft_v2.md` (EN) và `paper_draft_v2_vi.md` (VI) dựng từ `paper_draft_v1.md` / `_vi.md` (commit `d9a5957`), áp các mục của [`de_xuat_sua_ban_thao_20261130.md`](de_xuat_sua_ban_thao_20261130.md) theo góp ý của thầy ngày 30/11. v1 giữ nguyên để so sánh. Trạng thái: **nháp, chờ Dũng duyệt rồi gửi thầy**.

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
| §7 Kết luận | Viết lại, giới hạn ở một checkpoint, một cách dựng prompt, hai bộ dữ liệu | 2e; ý 1 |

Không đổi: Step 6 với B2 chuẩn (Bảng D, §4.5, phụ lục C; đã cập nhật từ 30/11), Bảng C theo ngưỡng B2 đã khóa, Hình 1 (vẽ bằng bản fit lại).

## Chờ duyệt

1. **SUP-LR.** Thầy nêu 0,1593 / 0,1939 (bản fit đã đăng ký). v2 đặt bản này cạnh bản fit lại (donor bank, tol 1e-8: 0,1534 / 0,1771), giống cách đặt ngưỡng đăng ký cạnh ngưỡng hồi cứu. Phán quyết như nhau ở cả hai: ΔMCC đạt biên ở cả hai bộ, AUROC chỉ đạt 0,68 trên ReVeal. Cần chốt bản nào là số chính trong tóm tắt (v2 đang nêu bản đăng ký trước).
2. **Tiêu đề:** phương án A (đang dùng) hay B ("A Diagnostic Replication of GRACE with Qwen3-Coder on Devign and ReVeal").
3. **Ext20:** v2 chưa có mục Ext20. Thư 30/11 xếp Ext20 (bản 28/11) vào khóa luận; tin 01/12 coi Ext20 là đóng góp phương pháp của bài tạp chí. Cần chốt: thêm ngay một mục thăm dò với số 28/11, hay chờ kết quả E1 trên PrimeVul.
4. **Phụ lục C2 / B1-H2 / v5:** chưa đưa vào bài; thư 30/11 xếp vào phụ lục khóa luận.
5. Tài liệu Wei et al. (2023) cần kiểm lại thông tin trước khi nộp.

## Dựng lại

`paper_draft_v2*.md` được dựng bằng script từ v1 và file đề xuất; mọi số trong v2 đều có trong v1, file đề xuất, `evidence/tables_prereg/table_A_metrics.csv`, sổ PA1 (`reproduction/evidence_20261130/pa1_canonical/contrasts.csv`) hoặc `reproduction/donor_sup_tol1e8_20261207/`.
