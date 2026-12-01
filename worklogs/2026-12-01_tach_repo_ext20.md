# 01/12/2026 — Tách Ext20 thành repo riêng `lave-vulnerability-detection`

**Người thực hiện:** Hiếu.
**Đích:** bài tạp chí. Không ảnh hưởng luận văn; Graduation-Project giữ nguyên.

## Bối cảnh

- Ngày 01/12, thầy coi Ext20 là đóng góp phương pháp của bài tạp chí. Thầy yêu cầu đóng băng Ext20 và kiểm tra trên dữ liệu mới (ưu tiên 1), chạy thêm một mô hình thứ hai (ưu tiên 2), kèm OSF amendment trước khi chạy.
- Repo `kazunguyen/Graduation-Project` trộn bản sao pipeline GRACE (283 MB), mã Ext20 và báo cáo luận văn. Nhóm thống nhất tách riêng Ext20.

## Đã làm

- Tạo repo **public** https://github.com/HuuHieu03/lave-vulnerability-detection.
  - Repo tách bằng `git filter-repo` từ Graduation-Project tại commit `fc73238`.
  - Giữ nguyên lịch sử: 48 commit của Dũng, cùng tác giả và ngày.
  - Dung lượng 57 MB, giảm từ khoảng 740 MB.
- **Các đường dẫn giữ lại:** `LAVE/`, `PQVE/`, `LAVE_Ablations/`, `evaluating/`, `manifest/`, cùng các đầu vào mã đọc trực tiếp:
  - `GRACE/benchmarking/` (gồm `benchmark_results.json`)
  - `GRACE/B2s/B2-nocpg/`
  - `GRACE/thresholds.json`
  - `GRACE/build_frozen_inputs.py`
  - `GRACE/freeze_research_data.py`
  - `GRACE/shared/environment/`

  Các file này giữ đúng đường dẫn cũ nên mã chạy không cần sửa.
- **Commit mới trong repo đó:**
  - README gốc: nguồn gốc bản tách, dữ liệu phải tải riêng, thứ tự chạy.
  - `worklogs/` có README và TEMPLATE: tên file `YYYY-MM-DD_<type>_<slug>.md` và header YAML thống nhất.
  - `my_workspace/` cho ghi chú cá nhân, nằm trong `.gitignore`.
- **Chưa có giấy phép**, theo quyết định tạm thời của nhóm. Việc này được ghi trong README và worklog của repo mới.

## Việc còn mở

| Việc | Ai |
|---|---|
| Chốt cấu hình Ext20 (bộ đặc trưng, pen1/pen10, chính sách ngưỡng) và gắn tag đóng băng trong repo mới | Dũng |
| Thống nhất giấy phép (gợi ý MIT hoặc Apache-2.0) rồi thêm `LICENSE` | Hiếu, Dũng |
| Mời Dũng làm collaborator | Hiếu |
| Từ nay, thay đổi mã Ext20 làm trong repo mới; nếu sửa ở Graduation-Project thì phải đồng bộ sang | Dũng |
| Sửa đường dẫn `/mnt/c/...` và link `../README.md` trong các README con; ghi nguồn gốc mã dựng prompt cho B2-nocpg | Dũng |
