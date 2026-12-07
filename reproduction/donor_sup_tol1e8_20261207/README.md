# SUP-LR fit trên donor bank, bộ giải chạy đến hội tụ (07/12/2026)

Đây là bộ số SUP-LR mà bài báo dùng từ ngày 07/12. Bản fit giống bản ngày 01/12 ([`../donor_sup_20261201/`](../donor_sup_20261201/)), chỉ khác tham số dừng của bộ giải: `tol=1e-8` thay cho mặc định `1e-4`. Với `tol=1e-4`, lbfgs dừng sớm (khoảng 150 vòng), và nghiệm khi đó phụ thuộc thứ tự dòng và máy chạy. Với `tol=1e-8`, bộ giải hội tụ (khoảng 1.000 vòng), và nghiệm không phụ thuộc hai yếu tố này. Ext20 dùng cùng bản fit này, theo bản sửa đổi đăng ký OSF.

| File | Nội dung |
|---|---|
| `fit_donor_sup_lr.py` | Fit `StandardScaler + LogisticRegression(C=1, lbfgs, L2, tol, max_iter=100000, random_state=42)` trên vector CodeT5 của donor bank (Devign 21.691, ReVeal 17.636 dòng, theo thứ tự train manifest). Chọn ngưỡng MCC trên validation, rồi ghi điểm theo định dạng anchor của PA1 |
| `anchor/` | Điểm SUP-LR validation/test seed 42 (không có nhãn), ngưỡng, `fit_manifest.json` (hash đầu vào, môi trường, số vòng lặp), `sup_lr_table_a.json` (chỉ số test cho Bảng A), `SHA256SUMS.txt` |
| `pa1_donor_sup_tol1e8/` | Sổ PA1 tính lại bằng `../donor_sup_20261201/_pa1_donor_sup.py`. Script không đổi, chỉ trỏ `ANCHOR` sang `anchor/` |

## Đầu vào

- `GRACE_B2_vector_embedding_bundle.zip` do Dũng gửi (SHA-256 `9564df7c1297a1b5d132c7eba92ad7705befb382a4043819c8b45e62e8cc38d7`). Script dùng `code_t5/<ds>/<split>/` (vector và manifest) và `donor_bank/freeze_evidence/<ds>/train_manifest.jsonl` (cờ `keep_in_bank`).
- `inputs.parquet` đóng băng của Graduation-Project (SHA-256 `192e4624…9d73`), chứa ID và nhãn validation/test.

Hai file này chỉ có trên máy nhóm. Hash của từng file con nằm trong `anchor/fit_manifest.json`.

## Chạy lại

Lượt chạy ngày 07/12 dùng WSL Ubuntu, Python 3.11.16, numpy 1.26.4, scikit-learn 1.5.2, mất khoảng 2 phút cho phần fit và 3 phút cho sổ PA1.

```bash
python reproduction/donor_sup_tol1e8_20261207/fit_donor_sup_lr.py --bundle <thư mục đã giải nén bundle> \
    --labels <inputs.parquet> --tol 1e-8 --out reproduction/donor_sup_tol1e8_20261207/anchor
python reproduction/donor_sup_20261201/_pa1_donor_sup.py \
    STEP6_supervised_anchors/runs/complementarity_step6/step6_lock_64fb2c99d904_rerun_canonical_b2_20261125 \
    reproduction/donor_sup_tol1e8_20261207/anchor reproduction/donor_sup_tol1e8_20261207/pa1_donor_sup_tol1e8
python reproduction/figures/make_paper_figures.py      # vẽ lại Hình 1
```

## Kết quả và đối chiếu

| | Devign | ReVeal |
|---|---|---|
| Ngưỡng (validation) | 0,36 | 0,15 |
| AUROC / AUPRC test | 0,6566 / 0,6335 | 0,7435 / 0,2657 |
| MCC test tại ngưỡng; F1 ở 0,5 | 0,2131; 0,5414 | 0,2415; 0,2364 |
| ΔMCC (SUP-LR − B2), KTC 95% | +0,1534 [0,0891; 0,2206], có lợi | +0,1771 [0,1048; 0,2493], có lợi |
| ΔAUROC, KTC 95% | +0,1261 [0,0872; 0,1674] | +0,1773 [0,1219; 0,2322] |

- **Khớp lượt kiểm solver của Dũng ngày 02/12** (`../sensitivity/inputs/lave_sup_lr_solver/sup_lr_solver_check.json`, ô `donor|1e-08|file`):
  - ReVeal trùng hoàn toàn;
  - Devign trùng ngưỡng và MCC, AUROC lệch dưới 10⁻⁶.
- **Kiểm tol 1e-4 trên cùng máy:** fit lại cách của ngày 01/12 cho ngưỡng Devign 0,36 và MCC 0,2167, trong khi máy của Dũng cho 0,35 và 0,2022. Đây chính là lý do chuyển sang tol 1e-8.
- **So với sổ PA1 ngày 01/12:** chỉ các dòng SUP-LR đổi. Ngoài ra có p Holm của hai dòng ReVeal (B2/B3, B2-rand/B2), nhưng chỉ ở mức 10⁻⁹⁷.
- Ghi nhận sai lệch: `CHANGES_AFTER_PREREG.md`, mục ngày 2026-12-07.
