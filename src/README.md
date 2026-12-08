# Công cụ hỗ trợ kiểm & gộp XML (`src/`)

Thư mục này chứa công cụ Bonus của Nhóm 7: [merge_and_review.py](merge_and_review.py), hỗ trợ quy trình gán nhãn cục bộ (local CVAT) và đối chiếu hai lượt gán độc lập.

## Chức năng
1. **`merge-xml`**: Gộp nhiều file CVAT 1.1 XML xuất cục bộ thành 1 file thống nhất (`exports/before/oms.xml` hoặc `exports/before/pose.xml`), tự động kiểm tra đủ/không thừa ảnh, không trùng lặp và khớp kích thước `width × height` theo `qc/pack_manifest.jsonl`.
2. **`diff-oms`**: Đối chiếu bản OMS lần 1 và các bản gán độc lập lần 2 theo ngưỡng IoU (`0.50` ghép cặp, cảnh báo `IoU < 0.85`), phát hiện box thiếu/thừa và sai khác thuộc tính (`label`, `seat`, `age`, `belt`, `can_review`).
3. **`diff-pose`**: Đối chiếu skeleton 17 điểm theo từng ghế (`seat`), báo sai khác trạng thái (`visible`/`occluded`/`outside`) và sai lệch tọa độ vượt ngưỡng pixel (`> 15 px`).

## Lệnh chạy lại & kiểm thử

```powershell
# Chạy unit test cho công cụ Bonus
.\.venv\Scripts\python.exe -m pytest tests/test_merge_and_review.py -q

# Ví dụ đối chiếu OMS độc lập (khi có các file incoming cục bộ)
.\.venv\Scripts\python.exe -m src.merge_and_review diff-oms `
  --primary exports/before/oms.xml `
  --indep work/incoming/An/oms_w08_An.xml:d22_wa08.jpg `
  --out reports/indep_oms_diff.csv
```
