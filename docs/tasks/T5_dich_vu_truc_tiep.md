# T5 – Dự báo trực tiếp

**Mục tiêu:** nhận dữ liệu HSL trực tiếp và phục vụ ETA cho từng trạm.

**Thư viện:** paho-mqtt, FastAPI, LightGBM. Không cần Kafka, Spark ở bản chạy cloud; giữ nguyên code BTL trong repo.

## Việc cần làm

1. `src/eta/live/state.py`: trạng thái từng chuyến và các đoạn vừa chạy xong trong 60 phút, giữ trong bộ nhớ, tự xóa bản ghi cũ. Dùng lại `parse_message` của `src/ingestion/hsl/collector.py`.
2. `src/eta/live/service.py`: khi xe rời trạm thì tính ETA cho tối đa 20 trạm phía trước, dùng đúng hàm đặc trưng của T3. Chuyến lạ hoặc thiếu lịch thì lùi về B1 rồi B0, và ghi rõ cách nào được dùng.
3. API: `GET /stops/{stop_id}/eta`, `GET /vehicles?route=` (nhiều tuyến, phân cách dấu phẩy), `GET /health` có số giây từ bản tin cuối. Dữ liệu cũ hơn 2 phút phải được đánh dấu là cũ.
4. Ghi lại mọi dự báo kèm thời điểm, và `src/eta/live/score.py` để chấm lại sau khi xe đã tới.
5. Nối `eta_provider` của T4 với dự báo trực tiếp.

## Nghiệm thu

- Chế độ phát lại (`--replay`) đọc file bronze theo thứ tự `received_at` thay cho MQTT. Đặc trưng và dự báo khi phát lại phải **khớp** với bản tính theo lô của T3 trên cùng mẫu; sai khác tối đa 0,1 giây.
- Test: bản tin tới muộn, bản tin lặp, mất kết nối rồi nối lại, bộ nhớ không tăng mãi khi phát lại nhiều giờ.
