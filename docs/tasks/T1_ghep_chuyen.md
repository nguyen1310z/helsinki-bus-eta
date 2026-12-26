# T1 – Ghép dữ liệu thành đoạn trạm → trạm

**Mục tiêu:** từ `data/bronze/events` và GTFS, tạo hai bảng sạch để mọi bước sau dùng chung.

**Thư viện:** DuckDB, pandas, numpy, pyarrow. Không dùng Spark: mỗi ngày xử lý riêng, vừa một máy.

## Đầu ra

`python -m src.eta.build_segments --oday 2026-12-28` (hoặc `--all`, bỏ qua ngày đã làm trừ khi có `--force`):

- `data/silver/stop_visits/oday=.../part.parquet`: mỗi dòng là một xe ghé một trạm.
  Cột: khóa chuyến (`oday, route, dir, start, topic_oper, veh`), `stop_id`, `stop_sequence`, `arr_ts`, `dep_ts`, `dwell_s`, `passed` (chạy qua không dừng), `sched_arr`, `sched_dep`, `delay_s` (dương = trễ), `shape_dist_m`, `arr_received_at`, `dep_received_at`.
- `data/silver/segments/oday=.../part.parquet`: mỗi dòng là một đoạn giữa hai trạm liền kề.
  Cột: khóa chuyến, `from_stop`, `to_stop`, `from_sequence`, `dep_ts`, `arr_ts`, `travel_s`, `sched_travel_s`, `dist_m`, `known_at` (lúc hệ thống biết kết quả đoạn này, tức `arr_received_at` của trạm đến).
- `data/silver/quality/oday=....json`: số dòng vào, ra, và số dòng loại theo từng lý do.

## Quy tắc

1. Ghép chuyến với GTFS bằng `route`, `dir`, `start`, `oday` và dịch vụ chạy trong ngày đó (`calendar`, `calendar_dates`). Dùng file GTFS mới nhất có ngày tải ≤ `oday`; không có thì lấy file cũ nhất và ghi vào quality.
2. Giờ đến = `arr`, giờ rời = `dep`; thiếu thì dùng `ars` / `pde` và đánh dấu. Bản ghi lặp: lấy cái đầu cho đến, cái cuối cho rời. Trạm chỉ có `pas`: `arr_ts = dep_ts`, `passed = true`.
3. `stop_sequence` lấy từ GTFS. Tuyến có thể ghé một trạm hai lần: phân biệt bằng thứ tự thời gian và `ttarr`/`ttdep`.
4. `shape_dist_m` là chiều dài dọc `shapes.txt`. Nếu GTFS có sẵn `shape_dist_traveled` thì dùng, và kiểm tra đơn vị bằng cách so với chiều dài tính từ tọa độ. Không có thì chiếu trạm lên lộ trình theo thứ tự không lùi.
5. Đoạn chỉ được tạo khi hai trạm liền kề trong lịch (`stop_sequence` kế nhau) và đều có dữ liệu. Không nối qua trạm bị thiếu.
6. Loại `travel_s <= 0` và tốc độ trung bình > 100 km/h. **Không** loại đoạn chạy chậm: đó là kẹt xe thật.

## Nghiệm thu

- Test bằng dữ liệu tự sinh cho từng trường hợp: chuyến bình thường, thiếu `arr`, thiếu trạm giữa, `pas`, bản ghi lặp, chuyến qua nửa đêm, hai xe cùng chuyến, trạm ghé hai lần, trạm có số 0 ở đầu mã.
- Chạy được trên `tests/data/hsl_sample`; mô tả PR ghi tỉ lệ sự kiện ghép được với lịch và lý do không ghép được.
- Chạy lại cho kết quả giống hệt.
- Tổng dòng vào = dòng dùng + dòng loại theo từng lý do.
