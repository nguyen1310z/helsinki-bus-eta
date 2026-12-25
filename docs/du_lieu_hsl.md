# Dữ liệu HSL

| Bảng | Nội dung |
|---|---|
| `data/bronze/events` | Xe tới, rời hoặc chạy qua trạm (`arr`, `ars`, `pde`, `dep`, `pas`), kèm giờ theo lịch `ttarr`, `ttdep` |
| `data/bronze/positions` | Vị trí, tốc độ. Đã lọc ở broker: chỉ lấy khi xe sang ô lưới khoảng 0,001 độ |
| `data/gtfs` | Trạm, lộ trình (`shapes.txt`), lịch chạy |

- `tst` là giờ UTC. `oday` là ngày khai thác, có thể kéo dài tới 04:30 sáng hôm sau.
- `dl` âm là trễ, dương là sớm (giây).
- `dir` 1/2 của HFP ứng với `direction_id` 0/1 của GTFS.
- Ghép chuyến với GTFS bằng tuyến + ngày + giờ xuất phát + chiều. Không dùng `trip_id` vì mã này đổi khi HSL tạo lại file.
- `route` là chuỗi và có thể chứa chữ cái, trong khi schema BTL để `route_id` kiểu INT. Phải đổi khi chuyển sang Helsinki.
- `odo` không đáng tin. Với xe buýt, `occu` chỉ có 0 hoặc 100.
- Dữ liệu ghi mỗi 5 phút, nên tắt máy đột ngột mất tối đa khoảng 5 phút cuối.
