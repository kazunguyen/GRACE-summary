# P4: chạy lại gói tái lập từ commit sạch (10/12/2026)

Theo phản hồi của thầy ngày 10/12 (mục 3): chạy gói tái lập từ một commit sạch với scikit-learn 1.5.2, ghi cách lấy dữ liệu đầu vào của SUP-LR, xác nhận lệnh dựng Bảng E.

**Cách chạy.**
- Bản checkout sạch tạo bằng `git worktree`, nằm ngoài thư mục làm việc, có `core.longpaths=true`.
- Môi trường mới: Python 3.12.4, numpy 2.1.3, scipy 1.15.3, scikit-learn 1.5.2, matplotlib 3.10.1 (`reproduction/requirements.txt`). Máy: Windows 11.

| Phần | Commit | Lệnh | Kết quả |
|---|---|---|---|
| Bảng A/B/C, Step 6 (Bảng D), sổ PA1 | `4787e5c` (bản thảo v2.1) | `python reproduction/reproduce_main_tables.py` | **PASS 27/27**, `relevant_paths_dirty: false`. Bảng A/B/C của cả hai bộ ngưỡng trùng byte với bản trong bài. Step 6 trùng lượt 25/11. Sổ PA1 11/11 trùng byte. Bản Step 6 chuẩn chỉ đổi 18 ô dự kiến, không phán quyết nào đổi. Thời gian: bảng 21 + 24 phút, Step 6 và PA1 khoảng 20 phút. Báo cáo: `REPRODUCTION_REPORT.md`, `reproduction_report.json` |
| Bảng E và đối chứng ALL-0 | `2db9236` | ba lệnh trong `reproduction/table_E/README.md` | 36 ước lượng và 72 cận CI khớp JSON gốc, sai lệch lớn nhất 3,26e-16. `table_E_full_precision.csv`, `computed_table_E.csv` và `routing_controls.csv` trùng byte với `reproduction/table_E/reference/`. Bộ định tuyến đạt kiểm gate và sáu ngân sách. Đầu ra ở `table_E/` |
| Bảng độ nhạy S1/S2 | `2db9236` | `python reproduction/sensitivity/build_sensitivity_tables.py` | Chạy xong, mọi đầu vào khớp hash. Đầu ra ở `sensitivity/sensitivity_tables.md` |

**Đầu vào SUP-LR.**
- Bản fit đã đăng ký (toàn bộ train, `tol=1e-4`) đọc từ `STEP6_supervised_anchors/runs/anchor/locked_step6_20261108/*/anchor_scores.csv`: 90.099 dòng, 2 tệp.
- Bản fit lại (donor bank, `tol=1e-8`) đọc từ `reproduction/donor_sup_tol1e8_20261207/anchor/`. Fit lại từ đầu cần bundle vector CodeT5 và `inputs.parquet` của nhóm; xem README của thư mục đó.
