# Báo cáo cá nhân Day 22 OMS — Nguyễn Trường An (2A202603110)

## Phần việc phụ trách

- **Vai trò**: Annotator 3.
- **Phạm vi**:
  - OMS lần 1 (Job 3 & Job 4): sửa box prelabel nhiễu `work_noisy.xml` trên 10 ảnh `d22_wa11.jpg`–`d22_wa20.jpg` (23 box sau sửa).
  - Gán độc lập lần 2 (OMS): `d22_wa08.jpg` (1 ảnh, 3 box — độc lập với bản của Nguyễn Hoàng Việt Anh).
  - Gán độc lập lần 2 (Pose): `d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg` (3 ảnh, 4 skeleton — độc lập với bản của Nguyễn Hoàng Việt Anh).

## Đóng góp và kiểm chéo

- **Đóng góp chính**: Sửa sạch toàn bộ lỗi cố ý trong `work_noisy.xml` trên 10 ảnh `d22_wa11`–`d22_wa20`, bao gồm:
  - Sửa lỗi `E_SEAT_LAYOUT` (`seat=S1` không hợp lệ) trên `d22_wa11.jpg`.
  - Bổ sung thuộc tính `belt` bị thiếu (`E_SCHEMA`) trên `d22_wa12.jpg` và `d22_wa19.jpg`.
  - Xử lý ca trùng ghế `R_DUP_SEAT` trên `d22_wa14.jpg` và bổ sung đầy đủ các ghế trẻ em trống (`child_seat`) bị thiếu trong prelabel (`d22_wa16`, `d22_wa17`, `d22_wa18`, `d22_wa20`).
- **Kiểm chéo cho thành viên khác**: Thực hiện gán độc lập lần 2 OMS trên `d22_wa08.jpg` (khớp 3/3 box với Việt Anh, `IoU = 0.909`) và gán độc lập Pose trên `d22_wa08`, `d22_wa13`, `d22_wa20` để reviewer đối chiếu chéo vị trí khớp.
- **Ca khó đã xử lý & tiếp thu review**: Trong 10 ảnh sửa từ prelabel, 5 box trẻ em (`d22_wa13`, `15`, `17`, `18`, `20`) đã sửa đúng `age=child` nhưng chưa bật `can_review=true` (gây cảnh báo `R_CHILD_REVIEW_FLAG`), và bản Pose độc lập còn để mặc định `seat=S3`. Sau khi reviewer đối chiếu với bản độc lập và ảnh gốc, toàn bộ 5 cờ `can_review=true` và biên box `d22_wa13` đã được cập nhật chuẩn vào `exports/after/oms.xml`.

## Bằng chứng

- Tệp xuất cục bộ đã nộp cho Lead: `oms_w11_w20_An.xml`, `oms_w08_An.xml`, `pose w08_w013_w020_An.xml`.
- Các ảnh & mã liên quan trong bài nộp cuối:
  - `d22_wa11.jpg`, `d22_wa12.jpg`, `d22_wa14.jpg`, `d22_wa19.jpg` (đã sửa sạch 3 ERROR + 1 REVIEW từ `work_noisy.xml`).
  - `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg`, `d22_wa18.jpg`, `d22_wa20.jpg` ghi nhận tại [qc/review_log.csv](../../qc/review_log.csv).
