# 01/12/2026 — Phân tích chiều thay đổi dự đoán khi đảo nhãn (cho luận văn)

**Người thực hiện:** Hiếu.
**Nhánh:** `docs/phase1-consolidation-20261125`.
**Đích:** luận văn của Dũng, gồm chương kết quả và phần chuẩn bị câu hỏi bảo vệ. Bài tạp chí có thể dùng lại sau.

## Bối cảnh

- Nhận xét của thầy ngày 30/11 coi độ nhạy nhãn của B2-flip là kết quả đáng chú ý nhất.
- Bảng C mới chỉ cho số dự đoán đổi: 554 trên Devign, 243 trên ReVeal. Bảng chưa cho biết các dự đoán đổi theo chiều nào.
- Trước khi làm đã fetch: không có commit mới trên remote.

## Đã làm

1. **Viết script** `Runs-management/analysis_flip_direction_20261201/flip_direction.py`.
   - Script đọc records test seed 42 của B1, B2, B2-flip, B2-rep, B2-nolabel và B2-labelonly theo `import_manifest.json`. Mã băm được kiểm, chấp nhận cả biến thể CRLF/LF.
   - Nhãn ví dụ lấy từ spec, cụm lấy từ `runs/final/groups.csv`, ngưỡng là ngưỡng khóa của B2.
   - Script không gọi mô hình và không chỉnh ngưỡng.
   - Chạy mất khoảng 3 phút trên CPU.
2. **Đầu ra** nằm trong `results/`:
   - `summary.json`: mọi số liệu cùng CI bootstrap cụm, 5.000 lượt, seed 20261117.
   - `rows_devign.csv` và `rows_reveal.csv`: mỗi hàm một dòng.
3. **Báo cáo cho luận văn:** `[Official]-Paper/luan_van_phan_tich_dao_nhan_20261201.md`. Báo cáo gồm câu hỏi, cách tính, bảng kết quả, ca minh họa, giới hạn, và gợi ý đặt vào chương nào cùng các câu hỏi bảo vệ.
4. **Ghi mục ngày 01/12** vào `CHANGES_AFTER_PREREG.md`, phân loại là phân tích thăm dò.

## Kết quả chính

**1. Khi đảo nhãn, dự đoán đổi chủ yếu theo chiều ngược nhãn mới:** 514/554 ca trên Devign (92,8% [90,6; 94,8]) và 187/243 ca trên ReVeal (77,0% [70,5; 83,0]).

**2. Hiệu ứng nhãn trên thang logit,** E = logit(s | "Vulnerable") − logit(s | "Non-vulnerable"):
- Trung bình −2,53 [−2,65; −2,41] trên Devign và −0,88 [−1,06; −0,71] trên ReVeal.
- Âm với cả hai loại nhãn.

**3. Chỉ có câu nhãn, không có mã ví dụ** (B2-labelonly so với B1): nhãn kéo dự đoán về phía nó, +1,15 trên Devign và +1,51 trên ReVeal. Chiều tác động đảo lại khi có mã ví dụ.

**4. Hệ quả cho độ chính xác:** hiển thị nhãn thật lại làm hại khi nhãn ví dụ khớp với hàm cần đoán. Trên Devign:
- Nhóm nhãn khớp: độ chính xác của B2 là 47,4%, của B2-flip là 62,0%.
- Nhóm nhãn không khớp: 57,9% so với 37,2%.
- Hai chiều gần như triệt tiêu nhau, nên độ chính xác tổng ít đổi.

**5. Hiệu ứng tăng theo độ giống Jaccard.** Ví dụ gần trùng (Jaccard ≥ 0,95) phần lớn mang nhãn ngược với hàm cần đoán: chỉ 25,4% khớp trên Devign và 16,4% trên ReVeal. Có thể đây là cặp bản có lỗi/đã sửa, nhưng chưa kiểm bằng commit.

**6. Độ vững:**
- Bỏ 225 bản ghi B2-flip Devign chạy trước khi đăng ký: 93,3% [91,2; 95,3], E = −2,55.
- B2-rep trùng tuyệt đối với B2.

## Ghi chú cho Dũng

- Các số đếm 554 (294/260) và 243 (100/143) khớp với worklog ngày 12/11 và Bảng C.
- So sánh với B2-nolabel bị lẫn khác biệt câu dẫn. E là đại lượng sạch nhất vì B2 và B2-flip chỉ khác nhau đúng một từ nhãn.
- Trong 6 ca minh họa của ReVeal, có 2 ca (889 và 63) đi theo nhãn. Đây là phần 23% thay đổi đi theo nhãn mới trên ReVeal.
- Các giả thuyết về cơ chế (đối chứng, thứ tự khối prompt, cặp có lỗi/đã sửa) chưa được kiểm. Kiểm các giả thuyết này cần chạy prompt mới, mà Giai đoạn 1 đã dừng. Nên để ở phần hướng phát triển.

## Việc tiếp theo

- **Dũng:** quyết định có đưa mục này vào chương kết quả của luận văn không. Gợi ý đặt ngay sau Bảng C. Có thể thêm một hình E theo nhóm Jaccard.
- **Phía tạp chí** (chưa làm): mục phương pháp đầy đủ, threats to validity, related work và data availability. Các mục này sẽ nằm trong file đề xuất riêng cho tạp chí.

## Bổ sung cùng ngày: file spec không nằm trong git

- `data/specs/*_test_15arms.jsonl` chỉ có trên máy nhóm, do dung lượng lớn.
- Script nay kiểm SHA-256 của hai file này với `test_specs_sha256` trong `11_Arm_B1H2_Evidence/kaggle_b1h2_test_20261106/delivery_manifest.json`.
- Chạy lại cho kết quả giống hệt. Chi tiết trong `worklogs/2026-12-01_de_xuat_tap_chi_phuong_phap_threats_related_data.md`.
