# T4 – Tìm chuyến từ A đến B (API)

**Mục tiêu:** người dùng chọn điểm đi, điểm đến và nhận các phương án đi xe buýt.

**Thư viện:** FastAPI, DuckDB, pandas, numpy. Chỉ dùng GTFS, chưa cần dữ liệu trực tiếp.

## Việc cần làm

1. `src/eta/planner.py`:
   - Nạp GTFS cho một ngày vào bộ nhớ.
   - Tìm trạm trong bán kính 600 m quanh A và B; đi bộ 1,2 m/s, khoảng cách đường chim bay × 1,3.
   - Thuật toán **RAPTOR**, tối đa 1 lần chuyển, cho đi bộ giữa hai trạm cách nhau tối đa 300 m, thời gian chuyển tối thiểu 2 phút.
   - Trả về tối đa 5 phương án không bị phương án khác trội hơn cả về giờ đến lẫn số lần chuyển.
   - Nhận tham số `eta_provider` (mặc định dùng lịch) để sau này thay bằng dự báo.
2. Router mới `src/backend/routers/planner.py`, chạy được khi **không có** PostgreSQL:
   - `GET /plan?from_lat=&from_lon=&to_lat=&to_lon=&depart_at=`: từng chặng gồm đi bộ, tuyến, trạm lên, trạm xuống, giờ.
   - `GET /places?q=`: tìm trạm theo tên cho ô chọn điểm, không phân biệt hoa thường và dấu (`toolo` tìm ra `Töölö`), tối đa 10 kết quả, gộp các trạm trùng tên nằm gần nhau.
3. Không có phương án thì trả danh sách rỗng kèm lý do, không trả lỗi 500.

## Nghiệm thu

- Test trên mạng lưới nhỏ tự tạo: đi thẳng; phải chuyển xe; B nằm trước A trên cùng tuyến (không được trả về); chuyến qua nửa đêm; không có đường; đi bộ nhanh hơn xe buýt.
- So với cách vét cạn trên ít nhất 50 mạng lưới ngẫu nhiên nhỏ: giờ đến sớm nhất phải trùng.
- Test API bằng `TestClient`, gồm cả tham số sai.
- Ghi thời gian nạp GTFS và thời gian một truy vấn trên mẫu dữ liệu vào mô tả PR.
