# Công cụ & Thí nghiệm Bonus (`src/`)

Thư mục này chứa hai công cụ Bonus của Nhóm 7 (đều có unit test trong `tests/`):

1. **[sam_assist.py](sam_assist.py)** *(Low-Light CLAHE + SAM ViT-H Box QC)*: tiền xử lý ảnh cabin thiếu sáng bằng Gamma + LAB-CLAHE, hậu kiểm độ khít bounding box OMS bằng **Segment Anything (`facebook/sam-vit-huge`)** theo ngưỡng `IoU >= 0.85` / `0.70` của rubric C2, và ghép XML theo từng job.
2. **[merge_and_review.py](merge_and_review.py)** *(Manifest-checked XML Merge & Independent-Pass Diff)*: gộp các file CVAT 1.1 XML gán cục bộ theo đúng `qc/pack_manifest.jsonl` và tự động đối chiếu hai lượt gán độc lập (IoU/thuộc tính OMS và trạng thái/tọa độ 17 điểm Pose).

## 1. Lệnh chạy lại

Từ thư mục gốc repo (sau khi kích hoạt `.venv`):

```powershell
# 1. Chạy toàn bộ unit test (starter + cả 2 tool bonus, không cần GPU/internet)
python -m pytest -q

# 2. Tăng sáng Gamma + LAB-CLAHE cho ảnh cabin tối (lưu ra work/, không sửa JPEG gốc)
python -m src.sam_assist enhance --images data/images --prefix d22_wa --out work/enhanced_preview

# 3. Hậu kiểm độ khít Box-vs-SAM-Mask IoU và xuất gợi ý box khít để reviewer đối chiếu
python -m src.sam_assist audit --xml demo/checkpoints/D3_corrected.xml --images data/images --out reports/sam_demo_audit

# 4. Đối chiếu bản OMS lần 1 với bản gán độc lập lần 2
python -m src.merge_and_review diff-oms --primary exports/before/oms.xml --indep work/incoming/An/oms_w08_An.xml:d22_wa08.jpg --out reports/indep_oms_diff.csv
```

## 2. Cách người review đối chiếu với ảnh

- Mở song song ảnh gốc trong `data/images/` và bản tăng sáng trong `work/enhanced_preview/` để phát hiện vật thể (`child_seat` trống, `item`, dây đai) nằm trong vùng bóng tối (`mean_luma < 65`).
- Đọc `sam_audit.csv` / `sam_audit.json` (`LOOSE_BOX`) và `indep_oms_diff.csv` / `indep_pose_diff.csv` (lệch thuộc tính, `IoU < 0.85`, lệch `seat` hoặc tọa độ khớp) rồi mở ảnh gốc trên CVAT để xác minh trước khi chốt `exports/after/`.

## 3. Giới hạn quan sát được

- **Tách vật chồng lấp**: Khi trẻ ngồi trong `child_seat` tối màu hoặc người mặc đồ đen trùng màu ghế, mask SAM từ một box prompt đơn lẻ có thể gộp một phần thành ghế vào người hoặc ngược lại → bắt buộc cần con người kiểm lại biên box và cờ `occluded`.
- **Không suy diễn thuộc tính ngữ nghĩa & Pose 17**: SAM chỉ sinh mask hình học 2D, không phân biệt được `age` (`adult`/`child`), `belt` (`fastened`/`not_fastened`/`unknown`), mã ghế `S3`–`S5` hay 17 khớp xương `skeleton`.
