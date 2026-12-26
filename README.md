# Helsinki Bus ETA

Dự báo thời gian xe buýt tới trạm (ETA) trên dữ liệu thật của Helsinki (HSL).

Project cá nhân, phát triển tiếp từ BTL nhóm môn Big Data (CO3137, HCMUT) về hệ thống xe buýt TP.HCM. Bản BTL dùng dữ liệu giả lập; project này thay bằng GPS thật để mô hình được đánh giá đúng.

## Trạng thái

- [x] Bộ gom dữ liệu thật từ HSL
- [ ] Ghép dữ liệu thành đoạn trạm → trạm, khoảng cách đo theo lộ trình (polyline)
- [ ] Chia train / validation / test theo thời gian
- [ ] So sánh: lịch chạy, trung bình lịch sử, Kalman, LightGBM, LightGBM + tốc độ trực tiếp
- [ ] Đổi schema, API và web sang mạng lưới Helsinki
- [ ] Tìm chuyến từ A đến B
- [ ] Đưa lên cloud, đo tải nhiều người dùng

Những mục chưa đánh dấu thì code hiện vẫn là bản BTL, chạy với dữ liệu giả lập TP.HCM.

Chi tiết từng việc: [docs/tasks](docs/tasks/README.md). Luật cho agent viết code: [AGENTS.md](AGENTS.md).

## Gom dữ liệu

```
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements-collector.txt
python -m src.ingestion.hsl.collector --minutes 5   # chạy thử
python -m src.ingestion.hsl.check_data              # xem đã gom được gì
python -m src.ingestion.hsl.fetch_gtfs              # lịch chạy, tải lại mỗi tuần
python -m src.ingestion.hsl.collector               # chạy lâu dài, Ctrl+C để dừng
python -m src.ingestion.hsl.make_sample             # cắt mẫu nhỏ để đưa lên git
```

Chạy lệnh từ thư mục gốc của repo. Dữ liệu nằm trong `data/bronze` và `data/gtfs`, không đưa lên git. Ý nghĩa các cột: [docs/du_lieu_hsl.md](docs/du_lieu_hsl.md).

## Phần kế thừa từ BTL

| Phần | Người làm | Kế hoạch |
|---|---|---|
| Kafka, Docker, simulator, nạp dữ liệu (`src/ingestion`, `docker-compose.yml`) | Phát | Giữ hạ tầng, thay simulator bằng HSL |
| Spark batch, streaming, Gold (`src/processing`, `src/benchmark`) | Nhật | Sửa theo dữ liệu mới |
| API và web (`src/backend`, `frontend`) | Minh | Đổi mạng lưới, thêm tìm chuyến |
| Mô hình ETA và khách (`src/ml`) | Nguyên | Giữ ETA, bỏ dự báo khách |

Lịch sử commit của cả nhóm được giữ nguyên. Tag `btl-co3137` là bản BTL cuối cùng; hướng dẫn chạy bản đó ở [docs/btl_huong_dan.md](docs/btl_huong_dan.md).

## Nguồn dữ liệu

© HSL (Helsinki Region Transport), giấy phép CC BY 4.0.
