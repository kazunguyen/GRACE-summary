# SUP-LR fit lại trên donor bank (01/12/2026)

Số SUP-LR dùng trong bản thảo từ 01/12. SUP-LR là hồi quy logistic trên embedding CodeT5 đóng băng, fit trên donor bank đã làm sạch (Graduation-Project, commit `268cabb`, lượt chạy `9fd9f5e`), thay cho bản fit trên toàn bộ train trong `STEP6_supervised_anchors/runs/anchor/locked_step6_20261108`.

| File | Nội dung |
|---|---|
| `export_donor_sup_lr.py` | Đọc cột 1 (`logit_semantic_lr`) của `LAVE/output/sup_predictions/<ds>/sup_<split>.npz` trong Graduation-Project, kiểm hash với `step1_manifest.json`, chọn ngưỡng MCC trên validation, ghi điểm theo định dạng anchor của PA1. Cần `inputs.parquet` có nhãn validation (chỉ có trên máy nhóm). |
| `anchor/` | Điểm SUP-LR validation/test seed 42, ngưỡng (Devign 0,35, ReVeal 0,10), `export_manifest.json` ghi hash đầu vào. Không chứa nhãn. |
| `_pa1_donor_sup.py` | Chạy `reproduction/_pa1_canonical.py` không đổi, chỉ trỏ `ANCHOR` của `recompute.py` sang `anchor/`. |
| `pa1_donor_sup/` | Sổ PA1 tính lại: `contrasts.csv`, `sensitivity.csv`, `provenance.json`. |
| `sup_lr_table_a.json` | AUROC, AUPRC, MCC tại ngưỡng, F1@0,5 của SUP-LR trên test, dùng cho Bảng A. |

Chạy lại (từ gốc repo):

```
python reproduction/donor_sup_20261201/export_donor_sup_lr.py <Graduation-Project> reproduction/donor_sup_20261201/anchor
python reproduction/donor_sup_20261201/_pa1_donor_sup.py STEP6_supervised_anchors/runs/complementarity_step6/step6_lock_64fb2c99d904_rerun_canonical_b2_20261125 reproduction/donor_sup_20261201/anchor reproduction/donor_sup_20261201/pa1_donor_sup
```

Lượt chạy 01/12: Windows 11, Python 3.11, khoảng 3 phút.
