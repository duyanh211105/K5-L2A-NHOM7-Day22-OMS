# Báo cáo cá nhân Day 22 OMS — Đinh Trường Phong (2A202603126)

## Phần việc phụ trách

- **Vai trò**: Annotator 1.
- **Phạm vi**:
  - OMS lần 1 (Job 1): `d22_wa01.jpg`–`d22_wa05.jpg` (5 ảnh trống, 8 box gồm 5 `person`, 2 `child_seat`, 1 `person` trẻ ở `S3`).
  - Pose lần 1 (Job 1): `d22_wa01.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` (4 ảnh, 5 skeleton 17 điểm).
  - Gán độc lập lần 2 (OMS): `d22_wa11.jpg`, `d22_wa13.jpg` (2 ảnh, 5 box — hoàn toàn độc lập với bản lần 1 của Nguyễn Trường An).

## Đóng góp và kiểm chéo

- **Đóng góp chính**: Hoàn thành gán nhãn OMS và Pose 17 điểm chuẩn CVAT 1.1 cho toàn bộ Job 1 (`d22_wa01`–`d22_wa05`), đảm bảo 0 lỗi `ERROR`, gán đủ `child_seat` cùng `person` trẻ và bật đúng `can_review=true` cho cả 2 ca trẻ (`d22_wa04.jpg`, `d22_wa05.jpg`).
- **Kiểm chéo cho thành viên khác**: Thực hiện gán độc lập lần 2 OMS trên `d22_wa11.jpg` và `d22_wa13.jpg` (phần sửa prelabel của Nguyễn Trường An):
  - `d22_wa11.jpg`: đồng thuận 100% (2 `person` ở `S3`, `S5`).
  - `d22_wa13.jpg`: phát hiện bản lần 1 thiếu cờ `can_review=true` trên box trẻ `S3` (`a227a59d85cedf62-b2`) và box `child_seat` bị rộng lên khoảng tối phía trên (`IoU=0.692`). Reviewer đã dùng tọa độ gọn `[72.0, 341.0, 382.0, 639.0]` từ bản độc lập để chốt vào `exports/after/oms.xml`.
- **Ca khó đã xử lý**: `d22_wa05.jpg` (`ccd364e53932983f-b1`, `ccd364e53932983f-p1`) là ảnh rất tối có trẻ nằm sâu trong nôi ở `S3`. Đã gắn `belt=unknown`, bật `can_review=true`, và đánh dấu trung thực trạng thái `occluded`/`outside` cho các điểm đầu–thân bị tối khuất (được reviewer xác nhận là `UNCERTAIN_SCOPE` hợp lệ).

## Bằng chứng

- Tệp xuất cục bộ đã nộp cho Lead: `phong_job1_oms.xml`, `phong_job1_pose.xml`, `phong_double_oms.xml`.
- Các ảnh & mã liên quan trong bài nộp cuối:
  - `d22_wa04.jpg` (`7fceb871ac636a18-b1`), `d22_wa05.jpg` (`ccd364e53932983f-b1`, `ccd364e53932983f-p1`).
  - `d22_wa13.jpg` (`a227a59d85cedf62-b1`, `a227a59d85cedf62-b2`) ghi nhận tại [qc/review_log.csv](../../qc/review_log.csv).
