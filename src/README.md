# Công cụ & Thí nghiệm Bonus — Low-Light CLAHE + SAM ViT-H Box QC (`src/sam_assist.py`)

Công cụ hỗ trợ tiền xử lý ảnh cabin thiếu sáng, hậu kiểm độ khít bounding box OMS bằng **Segment Anything (`facebook/sam-vit-huge`)** theo ngưỡng `IoU >= 0.85` / `0.70` của rubric C2, và ghép XML xuất từ nhiều job CVAT.

## 1. Lệnh chạy lại

Từ thư mục gốc repo (sau khi kích hoạt `.venv`):

```powershell
# 1. Chạy bộ unit test (không cần GPU/internet)
python -m pytest -q

# 2. Tăng sáng Gamma + LAB-CLAHE cho ảnh cabin tối (lưu ra work/, không sửa JPEG gốc)
python -m src.sam_assist enhance --images data/images --prefix d22_wa --out work/enhanced_preview

# 3. Hậu kiểm độ khít Box-vs-SAM-Mask IoU và xuất gợi ý box khít để reviewer đối chiếu
python -m src.sam_assist audit --xml demo/checkpoints/D3_corrected.xml --images data/images --out reports/sam_demo_audit

# 4. Ghép nhiều file XML CVAT 1.1 theo từng job thành 1 file sạch metadata
python -m src.sam_assist merge --inputs work/job1.xml work/job2.xml --out work/merged.xml
```

## 2. Cách người review đối chiếu với ảnh

- Mở song song ảnh gốc trong `data/images/` và bản tăng sáng trong `work/enhanced_preview/` để phát hiện vật thể (`child_seat` trống, `item`, dây đai) nằm trong vùng bóng tối (`mean_luma < 65`).
- Đọc `sam_audit.csv` / `sam_audit.json`: các hàng có `status = LOOSE_BOX` chỉ ra box có `box_mask_iou` thấp hơn ngưỡng rubric (`0.85` với cạnh ngắn `>= 50 px`, `0.70` với `[20, 50) px`). Người review mở đúng ảnh và `box_index` trên CVAT để kiểm tra trước khi chốt `exports/after/oms.xml`.

## 3. Giới hạn quan sát được

- **Tách vật chồng lấp**: Khi trẻ ngồi trong `child_seat` tối màu hoặc người mặc đồ đen trùng màu ghế, mask SAM từ một box prompt đơn lẻ có thể gộp một phần thành ghế vào người hoặc ngược lại → bắt buộc cần con người kiểm lại biên box và cờ `occluded`.
- **Không suy diễn thuộc tính ngữ nghĩa & Pose 17**: SAM chỉ sinh mask hình học 2D, không phân biệt được `age` (`adult`/`child`), `belt` (`fastened`/`not_fastened`/`unknown`), mã ghế `S3`–`S5` hay 17 khớp xương `skeleton`.
