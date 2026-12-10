# Bảng E (§4.7, Phụ lục E) và đối chứng định tuyến ALL-0 (Phụ lục C)

Các tệp trong thư mục này chép nguyên từ thư mục `paper/` của bộ công cụ thầy gửi ngày 10/12/2026 (`GRACE_bo_thuc_nghiem_cho_Hieu.zip`, SHA-256 `048d3cb5757ea04959ebeec65d12d60f6a43ca7ad9e6ca72bc1492542980a384`). Mục đích là dựng được Bảng E từ một commit sạch của repo này. Không chạy lại mô hình, không cần GPU.

## Đầu vào

| Tệp | Nội dung | Nguồn |
|---|---|---|
| `sources/evaluating_results_pen{1,10}.json` | ΔAUROC, ΔAP, ΔMCC của LAVE 149 so với PQVE 34 | `evaluating/results/{pen1,pen10}/benchmark.json`, repo `lave-vulnerability-detection` commit `536427e` |
| `sources/LAVE_Ablations_results_pen{1,10}.json` | 149 so với 47 và 47 so với 34 | `LAVE_Ablations/results/{pen1,pen10}/benchmark.json`, cùng commit |
| `sources/test_scores_and_groups.csv.gz` | 5.006 hàm test (Devign 2.732, ReVeal 2.274): ID, nhãn, mã cụm, điểm và ngưỡng đã khóa của từng mô hình | Ghép từ `frozen_test_predictions.csv` của LAVE (pen1, pen10), PQVE và hai đối chứng bỏ tương tác ở cùng commit. Git blob của từng tệp nguồn ghi trong `model_scores.lock.json`; SHA-256 của tệp ghép ghi trong `test_scores_and_groups.sha256` |
| `sources/routing_inputs.zip`, `step6_*.json`, `h52_shared_threshold.json` | Đầu vào chính thức của Step 6 B2 chuẩn và bộ định tuyến | Lượt chạy `step6_lock_64fb2c99d904_rerun_canonical_b2_20261125` của repo này |

Bảng E là phân tích thăm dò. Cấu hình: 14 lượt gọi Qwen; pen1 là bản chính, pen10 là độ nhạy; SUP-LR fit trên donor bank với `tol=1e-4`; mỗi mô hình có ngưỡng riêng chọn trên validation. Bootstrap ghép cặp 5.000 lần theo cụm (commit cho Devign, tệp nguồn cho ReVeal), seed 20261117, dùng chung các lần lấy mẫu cho mọi phép so.

## Lệnh

Dùng cùng môi trường với `reproduction/requirements.txt` (Python 3.12, numpy 2.1.3, scipy 1.15.3, scikit-learn 1.5.2):

```bash
python reproduction/table_E/build_tables.py --out runs/table_E
python reproduction/table_E/verify_scores.py verify --out runs/table_E/computed_table_E.csv
python reproduction/table_E/routing_controls.py --out runs/table_E/routing_controls.csv
```

Ý nghĩa từng lệnh:
- `build_tables.py`: đọc 36 ước lượng từ JSON gốc và ghi bảng pen1/pen10 (Anh và Việt) cùng `table_E_full_precision.csv`.
- `verify_scores.py`: tính lại AUROC, AP, MCC và bootstrap từ 5.006 điểm, rồi so 36 ước lượng và 72 cận khoảng tin cậy với JSON gốc. Ngưỡng sai lệch cho phép là 1e-8.
- `routing_controls.py`: huấn luyện lại bộ định tuyến Ridge trên validation và kiểm sáu ngân sách. Sau đó tính đối chứng ALL-0 trên đúng các hàm được chọn.

Kết quả tham chiếu nằm ở `reference/`. Ba tệp `table_E_full_precision.csv`, `computed_table_E.csv` và `routing_controls.csv` phải trùng byte (sau khi chuẩn hóa LF).

## Lượt kiểm

| Ngày | Máy | Kết quả |
|---|---|---|
| 10/12/2026 | Windows 11, Python 3.12.4, bản checkout làm việc | 36 ước lượng khớp; sai lệch lớn nhất so với JSON gốc 3,26e-16; ba tệp trùng byte với `reference/`; bộ định tuyến đạt kiểm gate và sáu ngân sách |
| 10/12/2026 | WSL, Python 3.11.16, thư mục kit | Sai lệch lớn nhất 3,3e-16 (worklog `2026-12-10_worklog_kiem-bo-cong-cu-cua-thay.md` của repo LAVE) |
