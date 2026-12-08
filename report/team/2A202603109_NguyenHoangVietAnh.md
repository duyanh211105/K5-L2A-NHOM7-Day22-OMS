# Báo cáo cá nhân Day 22 OMS — Nguyễn Hoàng Việt Anh (2A202603109)

## Phần việc phụ trách

- **Vai trò**: Annotator 2.
- **Phạm vi**:
  - OMS lần 1 (Job 2): `d22_wa06.jpg`–`d22_wa10.jpg` (5 ảnh trống, 9 box gồm `person`, `child_seat` trống/có trẻ và `item`).
  - Pose lần 1 (Job 2): `d22_wa08.jpg`, `d22_wa09.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg` (4 ảnh, 5 skeleton 17 điểm).
  - Gán độc lập lần 2 (OMS): `d22_wa15.jpg`, `d22_wa17.jpg` (phần phân công chính, đồng thời gán đối chiếu thêm trên tập ảnh độc lập).

## Đóng góp và kiểm chéo

- **Đóng góp chính**: Hoàn thành gán OMS cho 5 ảnh trống `d22_wa06`–`d22_wa10` (gồm các ca ghế trẻ em trống `d22_wa06`, `d22_wa07`, `d22_wa09`, ca có 2 người `d22_wa08`, và ca đồ vật `d22_wa10`), cùng 5 skeleton Pose 17 điểm cho Job 2.
- **Kiểm chéo cho thành viên khác**: Thực hiện gán độc lập lần 2 OMS trên `d22_wa15.jpg` và `d22_wa17.jpg` (phần sửa prelabel của Nguyễn Trường An):
  - Đồng thuận 100% về số lượng box, lớp nhãn, `seat`, `age`, `belt` (`IoU = 0.944` trên `d22_wa15` và `0.870` trên `d22_wa17`).
  - Phát hiện bản lần 1 chưa bật `can_review=true` cho 2 box trẻ (`74ee075b719f8332-b3` và `1de5b86e08166adf-b1`), giúp reviewer sửa sạch `R_CHILD_REVIEW_FLAG` trong bản cuối.
- **Ca khó đã xử lý & tiếp thu review**:
  - `d22_wa08.jpg`: gán chính xác cả 2 skeleton `S3` (trẻ em) và `S5` (người lớn), khớp với box OMS.
  - `d22_wa09.jpg` (`bfbfd55b1e3ce714-p1`): người lớn nghiêng người ở `S5`, hai cổ chân (điểm 16, 17) vượt mép dưới khung hình; sau khi reviewer rà checker phát hiện lỗi `E_POSE_GEOM` và nhầm thuộc tính `seat=S3`, đã phối hợp xác nhận chuyển sang `seat=S5` và bật `outside=1` cho điểm 16, 17 ở bản `after`.

## Bằng chứng

- Tệp xuất cục bộ đã nộp cho Lead: `VA_oms.zip`, `PoseVA.zip`, `VA_OMS_Pass2.zip`.
- Các ảnh & mã liên quan trong bài nộp cuối:
  - `d22_wa08.jpg` (`2e0451039b057f52-b2`), `d22_wa09.jpg` (`bfbfd55b1e3ce714-p1`, `bfbfd55b1e3ce714-b2`).
  - `d22_wa15.jpg` (`74ee075b719f8332-b3`), `d22_wa17.jpg` (`1de5b86e08166adf-b1`) ghi nhận tại [qc/review_log.csv](../../qc/review_log.csv).
