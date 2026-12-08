# Báo cáo nhóm Day 22 OMS — Nhóm 7

## Seat map và bộ dữ liệu

- **Ca học & nhóm**: Level 2 — Ca sáng (`class-a`), Nhóm 7 (4 thành viên).
- **Mã gói đề**: `class-a-student` gồm 20 ảnh bài làm `d22_wa01.jpg`–`d22_wa20.jpg` (kích thước `960×640`), trong đó 8 ảnh có `pose_required=true` (`d22_wa01`, `03`, `04`, `05`, `08`, `09`, `13`, `20`), 10 ảnh trống (`d22_wa01`–`10`) và 10 ảnh sửa từ prelabel nhiễu `work_noisy.xml` (`d22_wa11`–`20`). Manifest đối chiếu được lưu nguyên vẹn tại [qc/pack_manifest.jsonl](../../qc/pack_manifest.jsonl).
- **Seat map áp dụng**: `config/seat_maps/zoe_rear.json` (`zoe_rear_v1`, hàng sau Renault Zoe):
  - `S1`, `S2`: `not_present` (hàng trước không nhìn thấy — không gán).
  - `S3` (ghế trái ảnh), `S4` (ghế giữa), `S5` (ghế phải ảnh): `observable`.
- **Giấy phép & quy định dữ liệu**: Bộ ảnh render từ **SVIRO** theo giấy phép **CC BY-NC-SA 4.0** (xem [docs/DATA_USAGE.md](../../docs/DATA_USAGE.md)). Ảnh gốc của gói lớp và `work_noisy.xml` chỉ giữ cục bộ, không đưa lên fork public.

## Before/after và ca khó

### So sánh Before và After (`oms_lab compare`)

| Chỉ số | Before (`exports/before/`) | After (`exports/after/`) | Thay đổi |
|---|---:|---:|---|
| Số ảnh OMS / Pose | 20 / 8 | 20 / 8 | Giữ nguyên đủ phạm vi |
| Tổng số box OMS | 40 | 40 | Giữ nguyên (chỉnh gọn 1 box + bật 5 cờ `can_review`) |
| Tổng số skeleton Pose | 10 | 10 | Sửa `seat` và `outside=1` cho `d22_wa09.jpg` |
| Số `ERROR` | **2** | **0** | Đã xử lý sạch 2 lỗi `E_POSE_GEOM` |
| Số `REVIEW` | 9 (5 `R_CHILD_REVIEW_FLAG`, 3 `R_PENDING`, 1 `R_SCOPE`) | 9 (8 `R_PENDING`, 1 `R_SCOPE`) | 0 còn `R_CHILD_REVIEW_FLAG` |

### Các ca khó & xử lý bất đồng giữa 2 lượt gán độc lập

1. **Lỗi hình học & sai ghế Pose tại `d22_wa09.jpg` (`bfbfd55b1e3ce714-p1`)**:
   - *Phát hiện*: Checker báo 2 lỗi `E_POSE_GEOM` (điểm 16 và 17 có tọa độ `y=692.22` và `y=713.62` vượt quá chiều cao ảnh `640px`), đồng thời đối chiếu OMS–Pose phát hiện skeleton ghi nhầm `seat=S3` trong khi người lớn ngồi ở `S5`.
   - *Xử lý*: Mở ảnh gốc xác nhận người ngồi ở `S5` và hai cổ chân nằm ngoài mép dưới khung hình → sửa `seat=S5` và bật `outside="1"` cho điểm 16, 17 trong `exports/after/pose.xml`.
2. **Ca `UNCERTAIN_SCOPE` tại `d22_wa05.jpg` (`ccd364e53932983f-p1`)**:
   - *Phát hiện*: Checker báo `R_SCOPE` (*head evidence but fewer than 6 visible points*).
   - *Bằng chứng*: Ảnh cực tối, trẻ nằm sâu trong nôi ở `S3` khiến phần đầu và thân bị bóng tối che khuất (chỉ có 4 điểm khớp chân dưới ở trạng thái `visible`, mũi `id=1` và thân trên ở trạng thái `occluded`, mắt/tai `id=2..5` ở `outside`).
   - *Xử lý*: Xác nhận `UNCERTAIN_SCOPE` đúng theo guideline, giữ nguyên box OMS (`person`, `age=child`, `belt=unknown`, `can_review=true`) và giữ skeleton đã đánh dấu trung thực trạng thái `occluded`/`outside`.
3. **Thiếu cờ `can_review` trên 5 box trẻ em (`d22_wa13`, `d22_wa15`, `d22_wa17`, `d22_wa18`, `d22_wa20`)**:
   - *Phát hiện*: Bản lần 1 sửa từ `work_noisy.xml` (Nguyễn Trường An) đã gán đúng `age=child` nhưng chưa bật `can_review=true` (checker báo 5 `R_CHILD_REVIEW_FLAG`); đối chiếu bản gán độc lập lần 2 (Phong trên `d22_wa13`, Việt Anh trên `d22_wa15`, `d22_wa17`) đều bật `can_review=true`.
   - *Xử lý*: Kiểm tra trực quan cả 5 ảnh gốc, xác nhận đều là trẻ ngồi trên `child_seat` → bật `can_review=true` cho cả 5 box trong `exports/after/oms.xml`.
4. **Lệch biên box `child_seat` tại `d22_wa13.jpg` (`a227a59d85cedf62-b1`)**:
   - *Phát hiện*: Đối chiếu 2 lượt gán độc lập cho thấy `child_seat` có `IoU=0.692` (bản lần 1 có `ytl=296` dư khoảng tối phía trên từ prelabel, trong khi bản độc lập của Phong là `[72.0, 341.0, 382.0, 639.0]` ôm sát ghế hơn).
   - *Xử lý*: Reviewer đối chiếu ảnh gốc và cập nhật tọa độ gọn theo bản độc lập vào `exports/after/oms.xml`.
5. **Bất đồng thuộc tính `seat` trên bản Pose độc lập (`d22_wa08.jpg`, `d22_wa20.jpg`)**:
   - *Phát hiện*: Bản Pose độc lập lần 2 để mặc định `seat=S3` cho cả 2 người ở `d22_wa08.jpg` và cho trẻ ở `S5` tại `d22_wa20.jpg`.
   - *Xử lý*: Đối chiếu ảnh gốc xác nhận bản primary của Việt Anh gán đúng ghế (`S3` & `S5` ở `d22_wa08.jpg`, `S5` ở `d22_wa20.jpg`), giữ nguyên bản primary.

## QC và quyết định bàn giao

- **Tệp bằng chứng**:
  - Phiếu QC 4 (đủ 8/8 mục `yes` kèm bằng chứng): [qc/qc_form.csv](../../qc/qc_form.csv)
  - Nhật ký review (8 ca chi tiết): [qc/review_log.csv](../../qc/review_log.csv)
- **Quyết định bàn giao**: **Release**
- **Căn cứ**:
  1. Bản cuối (`exports/after/oms.xml` và `exports/after/pose.xml`) đạt **0 `ERROR`**, **0 `R_CHILD_REVIEW_FLAG`**, pass đầy đủ `oms_lab check --fail-on-confirmed-errors` và `oms_lab verify-submission`.
  2. Đối chiếu gán độc lập trên 5 ảnh OMS (`d22_wa08`, `11`, `13`, `15`, `17`) đạt **100% đồng thuận về số lượng box, lớp nhãn, `seat`, `age` và `belt`** (0 box thiếu/thừa, 0 ca bỏ sót trẻ em); các lệch nhỏ về `can_review` và biên box `d22_wa13` đã được sửa triệt để.
  3. Toàn bộ 10 skeleton Pose trên 8 ảnh khớp 1-1 với box `person` cùng ghế; 1 ca `UNCERTAIN_SCOPE` (`d22_wa05.jpg`) đã có bằng chứng trực quan rõ ràng.
  4. Đủ 8/8 mục phiếu QC 4 và nhật ký review log đầy đủ.

## Phân công và lệnh chạy lại

- **Danh sách thành viên và phân công**: [TEAM.md](../../TEAM.md) và [TASK_ASSIGNMENT.md](../../TASK_ASSIGNMENT.md).
- **Công cụ hỗ trợ (Bonus trong `src/`)**: Nhóm xây dựng hai công cụ có unit test đầy đủ (xem hướng dẫn tại [src/README.md](../../src/README.md)):
  - [src/sam_assist.py](../../src/sam_assist.py) + [tests/test_sam_assist.py](../../tests/test_sam_assist.py): nâng sáng ảnh cabin tối bằng Gamma + LAB-CLAHE và hậu kiểm độ khít bounding box OMS bằng `facebook/sam-vit-huge`.
  - [src/merge_and_review.py](../../src/merge_and_review.py) + [tests/test_merge_and_review.py](../../tests/test_merge_and_review.py): gộp các file CVAT 1.1 XML gán cục bộ theo manifest và tự động đối chiếu IoU/thuộc tính OMS & keypoint Pose giữa 2 lượt gán độc lập.

### Lệnh chạy lại toàn bộ quy trình kiểm tra

```powershell
# 1. Kích hoạt môi trường và chạy toàn bộ test (gồm test starter + test tool bonus)
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m oms_lab preflight --config config/lab.yaml

# 2. Chuẩn hóa, kiểm tra và so sánh before vs after
.\.venv\Scripts\python.exe -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
.\.venv\Scripts\python.exe -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
.\.venv\Scripts\python.exe -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
.\.venv\Scripts\python.exe -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
.\.venv\Scripts\python.exe -m oms_lab compare --before reports/before --after reports/after --out reports/compare

# 3. Làm sạch metadata và kiểm tra bài nộp cuối
.\.venv\Scripts\python.exe -m oms_lab strip-metadata
.\.venv\Scripts\python.exe -m oms_lab verify-submission
```
