# Báo cáo cá nhân Day 22 OMS — Đinh Trường Phong (2A202603126)

## Phần việc phụ trách

- **Vai trò**: Annotator 1 & Phát triển công cụ/thí nghiệm Bonus (`src/sam_assist.py`).
- **Phạm vi gán nhãn**:
  - **OMS lần 1 (Job 1)**: `d22_wa01.jpg`–`d22_wa05.jpg` (5 ảnh trống, tổng 8 box gồm 6 `person` và 2 `child_seat`).
  - **Pose lần 1 (Job 1)**: `d22_wa01.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` (4 ảnh yêu cầu pose, tổng 5 skeleton 17 điểm theo hệ tọa độ trái/phải ảnh).
  - **Gán độc lập lần 2 (OMS)**: `d22_wa11.jpg`, `d22_wa13.jpg` (2 ảnh, tổng 5 box gồm 3 `person`, 1 `child_seat`, 1 `item` — gán độc lập trực tiếp từ JPEG gốc, không mở `work_noisy.xml` hay bản gán lần 1 trước khi bàn giao).
- **Đóng góp công cụ & thí nghiệm Bonus (+10đ)**:
  - Xây dựng module `src/sam_assist.py` và bộ kiểm thử `tests/test_sam_assist.py` (kết hợp nâng sáng vùng tối Gamma + OpenCV LAB-CLAHE và hậu kiểm độ khít bounding box bằng `facebook/sam-vit-huge`, kèm lệnh `merge` ghép XML sạch metadata cho nhóm).

## Đóng góp và kiểm chéo

- **Kiểm chéo độc lập**:
  - Gán độc lập 100% trên `d22_wa11.jpg` (`person` người lớn ở `S3` và `S5`, đều `belt=not_fastened`) và `d22_wa13.jpg` (`child_seat` ở `S3`, trẻ nhỏ `person` với `age=child`, `can_review=true`, `belt=not_fastened` ở `S3`, và túi xách `item` ở `S5` `[538, 305, 820, 518]`). Xuất riêng `phong_double_oms.xml` bàn giao cho Lead/Reviewer (Trương Duy Anh) đối chiếu với lượt sửa prelabel của Nguyễn Trường An.
- **Ca khó đã giải quyết (`d22_wa05.jpg`)**:
  - **Vấn đề**: Ảnh cabin ban đêm cực tối (`mean_luma = 9.71 / 255`, nửa phải `S5` chỉ đạt `mean = 7.39`), nhìn mắt thường trên ảnh gốc rất dễ bỏ sót trẻ sơ sinh hoặc nghi ngờ có vật thể ẩn bên ghế `S5`.
  - **Cách xử lý**: Dùng `python -m src.sam_assist enhance` tạo bản xem trước tăng sáng Gamma + CLAHE (vẫn giữ nguyên JPEG gốc khi tạo task CVAT để bảo toàn SHA-256). Qua đối chiếu xác nhận `S4`, `S5` hoàn toàn trống; tại `S3` có nôi sơ sinh quay ngược (`child_seat` `[1, 356, 384, 639]`) và trẻ sơ sinh nằm bên trong (`person` `[172, 375, 352, 592]`, `age=child`, `belt=unknown`, bật `can_review=true`). Với Pose 17 trên `d22_wa05.jpg`, chỉ 4 khớp cổ chân và đầu gối (`ID 14, 15, 16, 17`) nằm trong vệt sáng nhìn rõ (`visible`), còn vùng đầu và thân trên chìm trong bóng tối lòng nôi → gán `occluded`/`outside` đúng thực tế để checker phát cảnh báo `R_SCOPE` (`REVIEW`) cho Reviewer ghi nhận vào `qc/review_log.csv`.
- **Nguồn công cụ bên ngoài (theo `RULES.md`)**:
  - Mô hình `facebook/sam-vit-huge` (`transformers.SamModel` / CVAT Serverless Interactor) và thuật toán cân bằng tương phản cục bộ `CLAHE` (`opencv-python` / `Pillow` + `numpy`). Toàn bộ kết quả đều được nạp lên CVAT kiểm tra lại bằng mắt trên từng khung hình.

## Bằng chứng

- **Kết quả tự kiểm trên 7 ảnh phụ trách (`reports/phong_check/summary.json`)**:
  - `n_images = 7`, `n_boxes = 13`, `n_poses = 5`, **`n_error = 0`**, `n_review = 4`.
  - 4 mục `REVIEW` đúng quy định guideline:
    - `R_PENDING` trên 3 ca trẻ em đã bật `can_review=true`: `d22_wa04.jpg` (`7fceb871ac636a18-b1`), `d22_wa05.jpg` (`ccd364e53932983f-b1`), `d22_wa13.jpg` (`a227a59d85cedf62-b1`).
    - `R_SCOPE` trên skeleton trẻ sơ sinh thiếu sáng `d22_wa05.jpg` (`ccd364e53932983f-p1`: *"head evidence but fewer than 6 visible points"*).
- **Chi tiết nhãn theo từng ảnh đã hoàn thành**:
  - `d22_wa01.jpg`: OMS `person` (`S3`, `adult`, `not_fastened`) + Pose `S3` (13 khớp `visible`, 2 tai `occluded`, 2 cổ chân `outside` ngoài khung dưới).
  - `d22_wa02.jpg`: OMS `person` (`S5`, `adult`, `not_fastened`), không yêu cầu Pose.
  - `d22_wa03.jpg`: OMS 2 `person` (`S3`, `S5`, đều `adult`, `not_fastened`) + Pose 2 skeleton (`S3` cúi nghiêng trái đủ 6 khớp `visible` + mốc đầu `occluded`; `S5` 14 khớp `visible`, cổ chân `outside`).
  - `d22_wa04.jpg`: OMS `child_seat` (`S3`) + `person` (`S3`, `child`, `not_fastened`, `can_review=true`) + Pose `S3` (15 khớp `visible`, 2 tai `occluded`).
  - `d22_wa05.jpg`: OMS `child_seat` (`S3`) + `person` (`S3`, `child`, `unknown`, `can_review=true`) + Pose `S3` (4 khớp chân `visible`, thân/đầu `occluded` → `R_SCOPE`).
  - `d22_wa11.jpg` *(độc lập lần 2)*: OMS 2 `person` (`S3`, `S5`, `adult`, `not_fastened`).
  - `d22_wa13.jpg` *(độc lập lần 2)*: OMS `child_seat` (`S3`) + `person` (`S3`, `child`, `not_fastened`, `can_review=true`) + `item` (`S5`, túi xách).
- **Bằng chứng thực nghiệm Bonus SAM ViT-H (`src/sam_assist.py`)**:
  - Trên bộ chuẩn demo `demo/checkpoints/D3_corrected.xml`: `n_boxes = 10`, `mean_iou = 0.9239` (8/10 box đạt ngưỡng `IoU >= 0.85`, phát hiện chính xác 2 ca biên tối `d22_d04.jpg` và `d22_d05.jpg` cần con người duyệt lại).
  - Trên 13 box OMS của Annotator 1: `mean_iou = 0.9475` (11/13 box khớp sát biên mask SAM `IoU >= 0.85`).
- **Lệnh chạy lại kiểm chứng**:
  ```powershell
  python -m pytest -q
  python -m src.sam_assist enhance --images data/images --prefix d22_wa --out work/enhanced_preview
  python -m src.sam_assist audit --xml demo/checkpoints/D3_corrected.xml --images data/images --out reports/sam_demo_audit
  ```
