# Tái tạo các bảng chính từ điểm đã lưu

Gói này dựng lại các bảng chính của bài GRACE (Option 1) chỉ từ dữ liệu và mã có trong repo, rồi so với số đang dùng trong bản thảo. Không chạy lại LLM, không cần GPU.

## Phạm vi

| Bảng trong bài | Dựng lại từ | So với |
|---|---|---|
| Bảng A (metric từng arm, SUP-LR/MLP/METRIC, ALL-0/ALL-1/RAND) | records 15 arm + điểm SUP, kit v1.2 `evaluate_final` | `[Official]-Paper/evidence/tables_prereg/`, `tables_corrected/` (trùng byte) |
| Bảng B (so sánh đăng ký, Holm của kit), Bảng C của kit (ngưỡng 0,5) | như trên | như trên (trùng byte) |
| Sổ so sánh ghép cặp PA1: Holm 22 phép, phân vùng full và lọc trùng, độ nhạy nhãn demo tại ngưỡng B2 đã khóa | `Runs-management/analysis_pa1_20261111/recompute.py` | `Runs-management/analysis_pa1_20261111/full_tables/` (trùng byte, bước đối chứng) |
| Bảng D, sửa/gây thêm lỗi H5.3, định tuyến (Step 6 với B2 chuẩn) | `STEP6_supervised_anchors/src/rerun_step6_canonical_b2.py` | lượt chạy 25/11 đã commit (trùng byte) |
| Sổ PA1 với Step 6 B2 chuẩn | sổ PA1, chỉ thay điểm P_pre/P_post bằng bản B2 chuẩn | sổ 11/11; chỉ được đổi các dòng P-PRE/P-POST và p Holm |

SUP-LR dùng trong bài từ 07/12 là bản fit trên donor bank với bộ giải chạy đến hội tụ (`tol=1e-8`); điểm, sổ PA1 và cách chạy lại ở [`donor_sup_tol1e8_20261207/`](donor_sup_tol1e8_20261207/README.md). Hình 1 vẽ lại bằng `reproduction/figures/make_paper_figures.py`.

Bảng độ nhạy S1 (SUP-LR theo tập train × `tol`) và S2 (Step 6 theo pipeline đăng ký, đặt cạnh bản viết lại của luận văn) dựng riêng bằng `reproduction/sensitivity/build_sensitivity_tables.py`; xem [`sensitivity/README.md`](sensitivity/README.md).

Bảng E (§4.7, LAVE so với PQVE, thăm dò) và đối chứng ALL-0 của Phụ lục C dựng bằng ba lệnh trong [`table_E/`](table_E/README.md), chép từ bộ công cụ thầy gửi ngày 10/12.

**Đầu vào của SUP-LR.**
- *Bản fit đã đăng ký* (toàn bộ train, `tol=1e-4`): điểm có sẵn trong `STEP6_supervised_anchors/runs/anchor/locked_step6_20261108/*/anchor_scores.csv`. Script đọc thẳng các tệp này.
- *Bản fit lại* (donor bank, `tol=1e-8`): điểm có sẵn trong `donor_sup_tol1e8_20261207/anchor/`. Muốn fit lại từ đầu thì cần bundle vector CodeT5 của nhóm và `inputs.parquet`. Hai tệp này chỉ có trên máy nhóm; mã băm và lệnh ở [README của thư mục đó](donor_sup_tol1e8_20261207/README.md).

Ngoài phạm vi: B3, B3-nodiff, B3-swap, B3-flip (thăm dò), chấm mù 30 ca, Ext20 trên dữ liệu mới. Hình trong bài vẽ bằng notebook `[Official]-Paper/figures/generating-figures/generate_figures_wsl.ipynb`; script này chỉ sinh hình mặc định của kit.

## Đầu vào (đều có trong git)

- Records test của 15 arm: 30 file nguồn ghi trong `runs/final/source_inventory.json`, kiểm SHA-256 từng file.
- Records validation: `runs/final/<dataset>/validation/...`, trùng SHA-256 với inventory.
- Điểm SUP: `STEP6_supervised_anchors/runs/anchor/locked_step6_20261108/*/anchor_scores.csv`.
- Kit v1.2: `docs/20261111/grace_diag_kit.zip` (SHA-256 `2b29dfd3…`).
- Giao thức và ngưỡng: `configs/protocol.yaml`, `configs/thresholds.prereg.json` (đăng ký), `configs/thresholds_corrected.json` (hiệu chỉnh hồi cứu).
- Step 6: joined CSV và đặc trưng H3-B của lock `step6_lock_64fb2c99d904`, B2 chuẩn trong `STEP6_supervised_anchors/inputs/b2_canonical_frozen_donor_20261102/`.

## Cách chạy

Cần Python 3.12 (đã kiểm với 3.12.4 trên Windows 11).

```powershell
py -3.12 -m venv .venv-repro
.\.venv-repro\Scripts\python.exe -m pip install -r reproduction\requirements.txt
.\.venv-repro\Scripts\python.exe reproduction\reproduce_main_tables.py
```

Trên Linux/WSL thay đường dẫn tương ứng (`.venv-repro/bin/python`).

Kết quả ghi vào `runs/reproduce/` (git bỏ qua thư mục `runs/`):

- `REPRODUCTION_REPORT.md`, `reproduction_report.json`: từng phép kiểm PASS/FAIL, phiên bản thư viện, thời gian từng bước, số Bảng D.
- `tables_prereg/`, `tables_corrected/`: Bảng A/B/C và hình mặc định của kit.
- `step6/`: Step 6 với B2 chuẩn.
- `pa1_control/`, `pa1_canonical/`: sổ PA1 bản 11/11 và bản dùng Step 6 B2 chuẩn; `pa1_canonical_vs_committed.csv` liệt kê từng ô thay đổi.
- `logs/`: stdout/stderr từng bước.

Tùy chọn: `--skip tables` bỏ bước chậm nhất; `--no-pa1-control` bỏ bước dựng lại sổ 11/11; `--work runs/<thư mục khác>` đổi nơi ghi (phải nằm trong repo). Mã thoát 0 khi mọi phép kiểm đạt.

## Thời gian

Lượt kiểm ngày 30/11 trên laptop Windows 11, Python 3.12.4, tổng 50 phút:

| Bước | Thời gian |
|---|---:|
| inputs, import | dưới 1 phút |
| Bảng A/B/C, ngưỡng đăng ký | 15,5 phút |
| Bảng A/B/C, ngưỡng hiệu chỉnh | 17,5 phút |
| Step 6 với B2 chuẩn | 14,5 phút |
| Sổ PA1: đối chứng và bản B2 chuẩn | 2 phút |

Báo cáo của lượt này: [evidence_20261130/REPRODUCTION_REPORT.md](evidence_20261130/REPRODUCTION_REPORT.md). Kết quả: đạt toàn bộ 27 phép kiểm (bảng A/B/C trùng byte với bản trong bài; Step 6 trùng lượt 25/11; sổ PA1 11/11 trùng byte). Báo cáo ghi `relevant_paths_dirty: true` vì lúc chạy, các script trong `reproduction/` chưa được commit; commit gốc là `b4c504e`.

**Lượt từ commit sạch ngày 10/12/2026** (bản thảo v2.1, scikit-learn 1.5.2, Python 3.12.4): PASS 27/27, `relevant_paths_dirty: false`. Bảng E và bảng độ nhạy cũng chạy lại được từ commit sạch. Xem [evidence_20261210_clean/](evidence_20261210_clean/README.md).

Sổ PA1 dùng Step 6 B2 chuẩn được lưu trong [evidence_20261130/pa1_canonical/](evidence_20261130/pa1_canonical/). So với sổ 11/11, chỉ đổi 18 ô của các dòng P-PRE/P-POST Devign ([danh sách](evidence_20261130/pa1_canonical_vs_committed.csv)), không phán quyết nào đổi.

## Lưu ý

- scikit-learn phải đúng 1.5.2. Với 1.3.2, P_pre/P_post lệch khoảng một dự đoán và bước Step 6 báo FAIL.
- Checkout Windows có thể đổi LF thành CRLF. Mọi phép so hash trong script chấp nhận cả bản đã chuẩn hóa LF.
- Records test công khai trong `runs/public_redacted/` đã bỏ nhãn nên không dùng được cho bước này; script đọc records nguồn có nhãn.
- Bảng C của kit dùng ngưỡng 0,5. Bài báo dùng bảng độ nhạy của sổ PA1 tại ngưỡng B2 đã khóa (`sensitivity.csv`, cột `mode = locked_B2`).
- Chiều lấy hiệu: Bảng B của kit theo `configs/protocol.yaml`; sổ PA1 là `arm_b − arm_a` (ghi trong `provenance.json`); Bảng D là P_post − P_pre.
