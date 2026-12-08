# Báo cáo cá nhân Day 22 OMS — Trương Duy Anh (2A202603027)

## Phần việc phụ trách

- **Vai trò**: Lead & Reviewer / QC của Nhóm 7 (ca sáng `class-a`).
- **Phạm vi**:
  - Thiết lập môi trường Python `.venv`, cài gói dữ liệu `class-a-student`, rà soát trước `work_noisy.xml` và soạn ghi chú calibration 4 ảnh `d22_c01`–`d22_c04`.
  - Phân công công việc cho 4 thành viên (`TEAM.md`, `TASK_ASSIGNMENT.md`) đảm bảo không trùng người giữa lượt gán 1 và lượt gán độc lập lần 2.
  - Xây dựng công cụ `src/merge_and_review.py` (kèm unit test `tests/test_merge_and_review.py`) để gộp 9 file CVAT 1.1 XML gán local của 3 thành viên vào `exports/before/` và đối chiếu tự động bản lần 1 với bản độc lập lần 2.
  - Thực hiện review trực quan, sửa lỗi và chốt `exports/after/oms.xml`, `exports/after/pose.xml`, hoàn thiện `qc/qc_form.csv`, `qc/review_log.csv`, `report/team/group_report.md`, chạy `strip-metadata` và `verify-submission`.

## Đóng góp và kiểm chéo

- **Kiểm chéo toàn bộ bài làm của 3 thành viên**:
  - *Đinh Trường Phong* (`d22_wa01`–`05`, Pose Job 1, indep OMS `wa11, wa13`): kiểm tra ca tối `d22_wa05.jpg`, xác nhận `R_SCOPE` (`UNCERTAIN_SCOPE`) hợp lệ; dùng box `child_seat` gọn hơn từ bản độc lập `d22_wa13.jpg` của Phong để cải thiện bản cuối.
  - *Nguyễn Hoàng Việt Anh* (`d22_wa06`–`10`, Pose Job 2, indep OMS `wa15, wa17`): phát hiện và sửa 2 lỗi `E_POSE_GEOM` (điểm 16, 17 vượt khung ảnh `y > 640`) cùng lỗi nhầm `seat=S3` → `S5` trên skeleton `d22_wa09.jpg`.
  - *Nguyễn Trường An* (`d22_wa11`–`20`, indep OMS `wa08`, indep Pose `wa08, wa13, wa20`): phát hiện 5 cảnh báo `R_CHILD_REVIEW_FLAG` (thiếu `can_review=true` trên box trẻ `d22_wa13, 15, 17, 18, 20`) và đối chiếu sửa dứt điểm trên bản `after`; ghi nhận lỗi quên đổi thuộc tính `seat` mặc định trong bản Pose độc lập `d22_wa08`, `d22_wa20`.
- **Ca khó đã giải quyết**: Xử lý đồng thời lỗi `E_POSE_GEOM` và lệch `seat` tại `d22_wa09.jpg` (`bfbfd55b1e3ce714-p1`) bằng cách đối chiếu trực quan ảnh gốc (người lớn ngồi `S5`, hai cổ chân vượt mép dưới ảnh), sửa `seat=S5` và bật `outside=1` cho điểm 16, 17 đưa số `ERROR` từ 2 xuống 0.

## Bằng chứng

- Kết quả checker trước/sau: `before` (2 ERROR, 9 REVIEW) → `after` (0 ERROR, 9 REVIEW gồm 8 `R_PENDING` + 1 `R_SCOPE`).
- Tệp bằng chứng trực tiếp:
  - [qc/qc_form.csv](../../qc/qc_form.csv) (8/8 mục QC 4)
  - [qc/review_log.csv](../../qc/review_log.csv) (8 dòng xử lý lỗi & bất đồng trên `d22_wa05`, `08`, `09`, `13`, `15`, `17`, `18`, `20`)
  - [report/team/group_report.md](group_report.md)
  - [src/merge_and_review.py](../../src/merge_and_review.py) và [tests/test_merge_and_review.py](../../tests/test_merge_and_review.py)
