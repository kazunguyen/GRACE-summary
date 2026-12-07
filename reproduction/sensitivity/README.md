# Bảng độ nhạy (S1, S2) dựng từ kết quả đã lưu

`build_sensitivity_tables.py` dựng hai bảng độ nhạy cho bài báo. Script không chạy mô hình, không cần GPU, và chỉ đọc file đã có trong repo hoặc đã chép vào `inputs/` kèm SHA-256.

| Bảng | Nội dung | Nguồn |
|---|---|---|
| S1 | SUP-LR − B2 (H5.1) theo 4 cách fit SUP-LR: tập train (toàn bộ train / donor bank) × `tol` (1e-4 như bản đăng ký / 1e-8) | `inputs/lave_sup_lr_solver/sup_lr_solver_check.json`: lượt kiểm Dũng chạy ngày 02/12/2026 trong WSL, chép nguyên từ `lave-vulnerability-detection` commit `325546e` (`ext20-input-ablations/sup_lr_solver/`) |
| S2 | Step 6 (H5.2, sửa/hỏng, H5.3) theo pipeline đã đăng ký, đặt cạnh bản viết lại của luận văn | Bản đăng ký: lượt chạy lại B2 chuẩn `step6_lock_64fb2c99d904_rerun_canonical_b2_20261125`, `[Official]-Paper/evidence/h52_shared_threshold.json` và sổ PA1 `evidence_20261130/pa1_canonical/contrasts.csv`. Bản viết lại: `inputs/graduation_final-v4/*.json`, chép từ `Complementarity/results/` của Graduation-Project tag `final-v4` (commit `cff656de`) |

## Chạy

```powershell
python reproduction\sensitivity\build_sensitivity_tables.py
```

- Script dừng nếu bất kỳ file nào trong `inputs/` lệch hash ghi ở `inputs/SHA256SUMS.txt`.
- Kết quả ghi vào `runs/reproduce/sensitivity/sensitivity_tables.md` và `.json`. Git bỏ qua thư mục `runs/`.
- `.gitattributes` đánh dấu `inputs/**` là `-text`, để Windows không đổi xuống dòng và làm lệch hash.

## Điểm chính

- **S1.** Chỉ cách fit donor bank với `tol` 1e-4 cho ΔMCC Devign dưới biên 0,15 (+0,1425, chưa kết luận). Ba cách còn lại đều trên biên (+0,1527 đến +0,1593). AUROC của SUP-LR trên Devign dưới 0,68 ở cả 4 cách (0,6559–0,6566). Trên ReVeal, cả 4 cách đều đạt.
- **S2.** Hai pipeline khác nhau ở 3 điểm:
  - SUP fit trên toàn bộ train hay trên donor bank;
  - ngưỡng của bộ phân loại nền chọn trên OOF của train hay trên validation;
  - B2 đọc ở ngưỡng 0,5 hay ở ngưỡng đã khóa.
- **Kết luận định tính của S2:**
  - H5.2 ở ngưỡng riêng loại trừ mức tăng 0,02 ở cả hai pipeline.
  - Ở ngưỡng chung, Devign đổi từ "loại trừ" (−0,0016) sang "chưa đủ bằng chứng" (+0,0135, cận trên 0,0255).
  - H5.3 đạt 2/4 tiêu chí trên Devign và 4/4 trên ReVeal ở cả hai pipeline.
- **Thời điểm:** bản viết lại được dựng sau khi nhóm đã xem tập test, nên chỉ dùng làm độ nhạy.
