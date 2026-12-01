# 01/12/2026 — Điền số SUP-LR theo bản fit trên donor bank (đính chính)

**Người thực hiện:** Dũng.
**Nhánh:** `docs/phase1-consolidation-20261125`.
**Lý do:** Hiếu nhờ hoàn thiện các file đã push ngày 30/11 và 01/12 trước khi gửi thầy, điền số theo lượt chạy mới nhất trong repo luận văn (Graduation-Project). Khi đối chiếu, số SUP-LR trong repo luận văn khác số trong bản thảo. Nhóm quyết định dùng số mới.

## Vì sao số SUP-LR đổi

- Bản thảo và thư của thầy ngày 30/11 dùng SUP-LR trong `STEP6_supervised_anchors/runs/anchor/locked_step6_20261108`. Bản này được fit trên **toàn bộ tập train chính thức**.
- Ngày 01/12, Graduation-Project (commit `268cabb`, lượt chạy lại `9fd9f5e`) fit lại SUP trên **donor bank đã làm sạch**, tức các hàng train có `keep_in_bank = true`. Đây là đúng tập mà các arm GRACE dùng để truy hồi ví dụ, nên mốc SUP-LR và prompt dùng cùng dữ liệu huấn luyện.
- Ngưỡng SUP-LR chọn lại trên validation theo cùng quy tắc MCC trên lưới 0,01–0,99: Devign 0,37 → 0,35; ReVeal 0,15 → 0,10.
- Việc fit lại diễn ra **sau khi đã xem test**. Đã ghi vào `CHANGES_AFTER_PREREG.md`, mục 01/12, và thêm một dòng vào bảng sai lệch §3.5 ở cả hai bản thảo.

## Đã làm

1. **Xuất điểm:** `reproduction/donor_sup_20261201/export_donor_sup_lr.py` đọc cột `logit_semantic_lr` từ `LAVE/output/sup_predictions/` của Graduation-Project, kiểm hash với `step1_manifest.json`, rồi ghi theo định dạng anchor của PA1 vào `reproduction/donor_sup_20261201/anchor/`. Thư mục này không chứa nhãn.
2. **Tính lại sổ PA1:** `reproduction/donor_sup_20261201/_pa1_donor_sup.py` chạy `_pa1_canonical.py` không đổi (Step 6 B2 chuẩn như 30/11), chỉ đổi `ANCHOR`. Kết quả nằm trong `reproduction/donor_sup_20261201/pa1_donor_sup/`. Chạy mất khoảng 3 phút.
3. **Đối chiếu:** ΔMCC và KTC của SUP-LR − B2 khớp tới 4 chữ số với `evaluating/results/pen1/model_comparison/sup_lr_vs_b2.json` của Graduation-Project.
4. **Sửa số trong:**
   - `paper_draft_v1.md` và `paper_draft_v1_vi.md`: Tóm tắt, §3.3 (mô tả SUP-LR), bảng sai lệch §3.5, Bảng A, Bảng B và §4.4.
   - `de_xuat_sua_ban_thao_20261130.md`: Bảng A đề xuất, hai đoạn tóm tắt đề xuất và bảng nguồn số.
   - `tap_chi_de_xuat_phuong_phap_threats_related_data_20261201.md`: thêm một ý ở internal validity và một ý ở data availability.

## Số cũ → số mới

**SUP-LR − B2, MCC tại ngưỡng khóa, phân vùng full, seed 42:**

| | Cũ | Mới | Kết luận theo biên 0,15 |
|---|---|---|---|
| Devign | +0,1593 [0,0952; 0,2267] | **+0,1425 [0,0787; 0,2102]** | Đạt δ → **Chưa đủ bằng chứng** |
| ReVeal | +0,1939 [0,1136; 0,2714] | **+0,1752 [0,1077; 0,2414]** | Vẫn đạt δ |

- McNemar: Devign p = 5,2·10⁻⁶ (thô), 6,8·10⁻⁵ (Holm). ReVeal p < 10⁻⁸⁸. Cả hai vẫn ghi "< 10⁻⁴".
- ΔAUROC: Devign +0,1254 → +0,1258; ReVeal +0,2048 → +0,1771.
- Phân vùng lọc trùng train: Devign ΔMCC +0,1909 → +0,1730; ReVeal +0,1734 → +0,1731.

**SUP-LR trên test (Bảng A):**

| | AUROC | AUPRC | MCC (τ) | F1@0,5 |
|---|---|---|---|---|
| Devign cũ | 0,6559 | 0,6321 | 0,2190 (0,37) | 0,5434 |
| Devign mới | 0,6563 | 0,6332 | 0,2022 (0,35) | 0,5398 |
| ReVeal cũ | 0,7709 | 0,2841 | 0,2584 (0,15) | 0,2323 |
| ReVeal mới | 0,7433 | 0,2679 | 0,2396 (0,10) | 0,2186 |

- Tiêu chí AUROC 0,68 vẫn chỉ đạt trên ReVeal.
- Sổ PA1 đổi 10 dòng: 8 dòng SUP-LR, cộng p Holm của hai dòng khác (ReVeal B2/B3 phân vùng full, ReVeal B2-rand/B2 phân vùng lọc) ở mức 10⁻⁹⁷ và 10⁻¹²². Không phán quyết nào khác đổi. `sensitivity.csv` không đổi.

## Đính chính cần báo thầy

- Thư ngày 30/11 của thầy trích "SUP-LR cao hơn B2 lần lượt là 0,1593 và 0,1939 MCC". Với bản fit trên donor bank, hai số này là **0,1425 và 0,1752**. Trên Devign, ước lượng điểm thấp hơn biên đăng ký 0,15.
- Thông điệp chính không đổi: mô hình có giám sát đơn giản vẫn vượt B2 rõ rệt, và KTC trên cả hai tập đều nằm trên 0.

## Chưa đồng bộ (cần quyết định hoặc làm tiếp)

- **Step 6, Bảng D, §4.5, Phụ lục C** vẫn dùng đặc trưng SUP của mốc cũ (joined CSV và `xpre` H3-B đã khóa). Graduation-Project không chạy lại Step 6 của Giai đoạn 1; ở đó P_pre/P_post là PQVE/LAVE, là mô hình khác. Nếu muốn đồng bộ hoàn toàn, cần chạy lại Step 6 với `LAVE/locked_h3b/donor_bank_fit/`.
- **Hình 1 (ROC)** vẫn vẽ đường SUP-LR cũ. Cần vẽ lại bằng `[Official]-Paper/figures/generating-figures/generate_figures_wsl.ipynb`.
- **Bảng kit** trong `[Official]-Paper/evidence/tables_*` và gói `reproduction/reproduce_main_tables.py` vẫn dựng SUP-LR cũ, nên chú thích Bảng A vẫn trỏ về commit `bc4b745`. Số SUP-LR mới lấy từ `reproduction/donor_sup_20261201/`.
- **Các chỗ [KIỂM] trong file đề xuất tạp chí chưa điền:**
  - Phiên bản Joern: trên máy Dũng có hai bản trong WSL, `/opt/joern` (bản cũ, còn `fuzzyc2cpg.sh`) và `~/tools/joern` (zip ngày 08/09/2026, flatgraph 0.1.32). Chưa xác định được bản nào đã sinh CPG cho các spec.
  - Renderer của B2, đối chiếu repo GRACE gốc, tác giả arXiv 2609.37669, DOI Vul-RAG và DOI OSF: chưa kiểm.
