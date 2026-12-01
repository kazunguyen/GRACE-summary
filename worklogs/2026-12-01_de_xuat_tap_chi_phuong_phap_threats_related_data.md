# 01/12/2026 — Đề xuất cho bản nộp tạp chí: phương pháp, threats, related work, data availability

**Người thực hiện:** Hiếu.
**Nhánh:** `docs/phase1-consolidation-20261125`.
**Đích:** bài tạp chí. Không phục vụ trực tiếp mốc luận văn.

## Đã làm

- **Fetch trước khi làm:** không có commit mới trên remote.
- **Soạn file đề xuất** `[Official]-Paper/tap_chi_de_xuat_phuong_phap_threats_related_data_20261201.md`. Bản thảo chưa bị sửa; Dũng duyệt rồi mới dán. File gồm bốn mục:
  1. **Mục 3.2 viết đầy đủ:** cách chấm điểm, bố cục prompt (câu chữ nguyên văn từ `probes.py`), ngân sách token, cách dựng graph, làm sạch kho, truy hồi (theo `retrieval_engine.py`) và câu dẫn ví dụ của từng arm. Kèm bảng khác biệt giữa bài GRACE, mã GRACE và nghiên cứu này.
  2. **Threats to validity** chia 5 phần: internal, construct, external, conclusion và reliability.
  3. **Related work:** 16 tài liệu, mỗi tài liệu đã đối chiếu trên trang gốc ngày 01/12, kèm đoạn văn thay đoạn 2–3 của §2.
  4. **Data availability** và kế hoạch DOI, kèm danh sách việc phải kiểm trước khi công bố.

### Số liệu mới tính cho mục phương pháp

Tính từ records B2 test seed 42, trường `tokens`. Không chạy mô hình.

| | Devign | ReVeal |
|---|---|---|
| Số hàm bị cắt mã | 47 | 47 |
| Số hàm bị cắt ví dụ | 200 | 88 |
| Số hàm chạm trần 40 nút | 2.126 / 2.732 | 1.484 / 2.274 |
| Trung vị số cạnh hiển thị | 14 | 14 |
| Số hàm thiếu graph (Joern lỗi) | 2 | 23 |
| Độ dài prompt: trung vị / tối đa (token) | 2.112 / 6.077 | 1.901 / 6.077 |
| Token tham lam (0 / 1) | 954 / 1.778 | 1.228 / 1.046 |

- Không prompt nào chạm trần 80 cạnh.

## Sửa ở phân tích đảo nhãn (việc 1, cùng ngày)

- File spec `data/specs/*_test_15arms.jsonl` **không nằm trong git**: khoảng 1,4 GB cho cả 4 file, chỉ có trên máy nhóm.
- Script `flip_direction.py` nay kiểm SHA-256 của hai file spec test với `test_specs_sha256` trong `11_Arm_B1H2_Evidence/kaggle_b1h2_test_20261106/delivery_manifest.json`. Docstring và báo cáo luận văn đã ghi rõ điều này.
- Chạy lại cho kết quả giống hệt: `rows_*.csv` trùng hash. `summary.json` chỉ thêm trường `spec_sha256`.

## Chỗ cần Dũng xác nhận ([KIỂM] trong file)

- Phiên bản Joern.
- B2 test có dùng đúng renderer Figure 6 của kit không. Records B2 do runner Kaggle sinh.
- Cột "GRACE (released code)" cần đối chiếu lại với repo GRACE công khai.
- Tác giả của arXiv 2609.37669, DOI TOSEM của Vul-RAG, DOI của bản đăng ký OSF.
- Giấy phép: repo chưa có `LICENSE`. Cần kiểm điều khoản phân phối lại mã nguồn trong Devign/ReVeal, và chính sách ẩn danh của tạp chí.

## Việc tiếp theo

- **Dũng:** duyệt và dán từng mục vào bản thảo EN; cập nhật trích dẫn Ding et al. thành ICSE 2025.
- **Nhóm và thầy:** chọn tạp chí, chọn giấy phép, quyết định cách phát hành spec.
- **Sau khi bài chốt:** merge, gắn tag, tạo DOI qua Zenodo, thay link trong bài.
