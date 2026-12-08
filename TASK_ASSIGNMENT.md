# Phân công công việc — Nhóm 7 (Day 22 OMS · Ca sáng `class-a`)

- **Gói đề**: `class-a-student` (`d22_wa01.jpg` – `d22_wa20.jpg`, 20 ảnh OMS, 8 ảnh Pose)
- **Seat map**: `config/seat_maps/zoe_rear.json` (chỉ gán `S3`, `S4`, `S5`; **không** gán `S1`, `S2`)
- **Tài liệu bắt buộc đọc trước khi gán**: [docs/GUIDELINE.md](docs/GUIDELINE.md) và [STUDENT_LAB.md](STUDENT_LAB.md)

---

## 1. Bảng phân công chi tiết (4 thành viên)

| Thành viên (MSSV) | Vai trò | Lần 1 — OMS (`class-a-Nhom7-OMS`) | Lần 1 — Pose (`class-a-Nhom7-Pose`) | Gán độc lập lần 2 (task riêng) | Báo cáo cá nhân |
|---|---|---|---|---|---|
| **Trương Duy Anh** (`2A202603027`) | **Lead & Reviewer / QC** | Setup repo, cài gói, tạo task CVAT & upload `work_noisy.xml`, export `before` | Tạo task Pose, export `before` | Đối chiếu 2 bản gán, chốt `after`, điền `qc_form.csv` & `review_log.csv`, chạy checker & nộp bài | [2A202603027_TruongDuyAnh.md](report/team/2A202603027_TruongDuyAnh.md) |
| **Đinh Trường Phong** (`2A202603126`) | **Annotator 1** | **Job 1**: `d22_wa01`–`d22_wa05` (5 ảnh trống) | **Job 1**: `d22_wa01`, `d22_wa03`, `d22_wa04`, `d22_wa05` (4 ảnh) | **OMS**: `d22_wa11`, `d22_wa13` (2 ảnh) | [2A202603126_DinhTruongPhong.md](report/team/2A202603126_DinhTruongPhong.md) |
| **Nguyễn Hoàng Việt Anh** (`2A202603109`) | **Annotator 2** | **Job 2**: `d22_wa06`–`d22_wa10` (5 ảnh trống) | **Job 2**: `d22_wa08`, `d22_wa09`, `d22_wa13`, `d22_wa20` (4 ảnh) | **OMS**: `d22_wa15`, `d22_wa17` (2 ảnh) | [2A202603109_NguyenHoangVietAnh.md](report/team/2A202603109_NguyenHoangVietAnh.md) |
| **Nguyễn Trường An** (`2A202603110`) | **Annotator 3** | **Job 3 & Job 4**: `d22_wa11`–`d22_wa20` (10 ảnh sửa từ `work_noisy.xml`) | *(không gán lần 1)* | **OMS**: `d22_wa08` (1 ảnh)<br>**Pose**: `d22_wa08`, `d22_wa13`, `d22_wa20` (3 ảnh) | [2A202603110_NguyenTruongAn.md](report/team/2A202603110_NguyenTruongAn.md) |

> **Lưu ý nguyên tắc gán độc lập**:
> - Người gán độc lập lần 2 **không** trùng với người gán lần 1 trên cùng ảnh và **không** mở XML của người gán lần 1 trước khi cả hai đã export.
> - Sau khi xong, gửi XML độc lập cho Lead/Reviewer (Trương Duy Anh) để đối chiếu và ghi bất đồng vào `qc/review_log.csv`.

---

## 2. Lộ trình làm việc theo 4 Checkpoint

### CP1 — Setup & Calibration (0–45 phút)
- **Cả nhóm**: Mở 4 ảnh calibration (`data/images/d22_c01.jpg`–`d22_c04.jpg`), thống nhất quy ước `seat`, `age`, `belt`, `child_seat`, `can_review`, `occluded` và Pose 17 điểm (ID 1–17 theo ảnh: chẵn bên phải ảnh, lẻ bên trái ảnh, mũi là 1).
- **Trương Duy Anh**:
  - Tạo 2 task trên CVAT:
    - `class-a-Nhom7-OMS`: 20 ảnh `d22_wa01.jpg`–`d22_wa20.jpg`, import labels từ `config/cvat_oms_labels.json`, **Segment size = 5**, **Overlap = 0** (ra 4 job), upload prelabel `data/prelabels/work_noisy.xml` (định dạng CVAT 1.1).
    - `class-a-Nhom7-Pose`: 8 ảnh (`d22_wa01`, `03`, `04`, `05`, `08`, `09`, `13`, `20`), import labels từ `config/cvat_pose_labels.json`, **Segment size = 4**, **Overlap = 0** (ra 2 job).
  - Giao job trên CVAT cho Phong, Việt Anh, An và tạo task riêng cho phần gán độc lập lần 2.

### CP2 — Gán lần đầu & Gán độc lập (45–150 phút)
- **Phong, Việt Anh, An**: Gán song song các job được giao bằng **Shape** (không dùng Track).
  - Kiểm kỹ: ghế trẻ em trống vẫn gán `child_seat`; ca xác nhận trẻ (`age=child`) bật `can_review=true`; `belt=fastened` chỉ khi thấy rõ dây chéo vai–hông; điểm Pose không nhìn thấy/ngoài khung bật `outside=1`.
  - Hoàn thành cả phần **gán độc lập lần 2** theo bảng trên.
- **Trương Duy Anh**: Khi cả 3 bạn hoàn tất lần 1, export **CVAT for images 1.1** (tắt *Save images*) lưu vào `exports/before/oms.xml` và `exports/before/pose.xml`.

### CP3 — Review, QC & Xuất bản cuối (150–210 phút)
- **Trương Duy Anh** (cùng sự hỗ trợ giải trình của Phong, Việt Anh, An):
  - Đối chiếu bản gán lần 1 với bản độc lập lần 2; ghi mọi bất đồng và lỗi checker vào `qc/review_log.csv`.
  - Sửa trực tiếp trên CVAT và export bản cuối vào `exports/after/oms.xml` và `exports/after/pose.xml`.
  - Điền đủ 8 mục trong `qc/qc_form.csv`.
  - Chạy bộ lệnh tự kiểm:
    ```powershell
    .\.venv\Scripts\python.exe -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
    .\.venv\Scripts\python.exe -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
    .\.venv\Scripts\python.exe -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
    .\.venv\Scripts\python.exe -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
    .\.venv\Scripts\python.exe -m oms_lab compare --before reports/before --after reports/after --out reports/compare
    ```

### CP4 — Hoàn thiện báo cáo & Nộp bài (210–240 phút)
- **Từng thành viên**: Điền đầy đủ báo cáo cá nhân của mình trong `report/team/<MSSV>_<HoTen>.md` (phần việc, kiểm chéo, bằng chứng tên ảnh/annotation).
- **Trương Duy Anh**:
  - Hoàn thiện `report/team/group_report.md` (đủ 4 mục + quyết định Release/Hold/Rework).
  - Chạy `strip-metadata` và `verify-submission`:
    ```powershell
    .\.venv\Scripts\python.exe -m oms_lab strip-metadata
    .\.venv\Scripts\python.exe -m oms_lab verify-submission
    ```
  - Commit, push, tạo tag `day22-submission` và push tag. Cả 4 thành viên nộp cùng URL fork public trên LMS.

---

## 3. Lưu ý quan trọng về Git
- **KHÔNG** push ảnh gói lớp (`d22_wa*.jpg`), file `.zip`, hay `work_noisy.xml` lên GitHub (`.gitignore` đã chặn sẵn, nhưng cần kiểm tra `git status` trước khi commit).
- Giữ nguyên file `qc/pack_manifest.jsonl` đã cài từ gói `class-a-student`.
