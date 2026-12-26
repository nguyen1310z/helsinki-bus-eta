# T2 – Bộ đánh giá và baseline

**Mục tiêu:** một thước đo chung, chặt chẽ, để mọi mô hình phải thắng được các cách làm đơn giản.

**Thư viện:** như T1.

## Bài toán

Tại `t0` = lúc hệ thống nhận được sự kiện xe **rời** trạm i (`dep_received_at`), dự báo giờ đến trạm i+k, với k ∈ {1, 3, 5, 10, 20}. Nhãn: `arr_ts(i+k) − t0`, tính bằng giây. Chỉ đưa vào mẫu có nhãn thật.

## Việc cần làm

1. `src/eta/split.py`: chia theo `oday` liên tiếp thành train / validation / test theo tỉ lệ 60/20/20, không xáo trộn. Lưu ngày biên vào `configs/split.json` và mọi script đọc từ đó. Tối thiểu 10 ngày, ít hơn thì báo lỗi rõ ràng.
2. `src/eta/samples.py`: tạo bảng mẫu dự báo từ `silver`.
3. `src/eta/baselines.py`, cùng một giao diện `fit(train)` và `predict(samples)`:
   - **B0 – lịch chạy, giữ nguyên độ trễ:** thời gian còn lại theo lịch, coi độ trễ hiện tại không đổi.
   - **B1 – trung bình lịch sử:** trung vị `travel_s` từng đoạn theo khung giờ và loại ngày, chỉ tính từ train, cộng thời gian dừng trung vị. Thiếu dữ liệu thì lùi dần: đoạn + giờ → đoạn → tốc độ chung × `dist_m`.
   - **B2 – Kalman:** với mỗi đoạn, trạng thái là tỉ lệ thời gian chạy thực tế so với B1, cập nhật bằng các xe vừa chạy qua có `known_at <= t0`. Nhiễu chọn trên validation.
4. `src/eta/evaluate.py`: MAE, trung vị, P90, sai lệch trung bình (bias), theo k, theo khung giờ, ngày thường/cuối tuần/ngày lễ. Khoảng tin cậy 95% bằng bootstrap **theo ngày**, không theo dòng. Xuất JSON và bảng markdown.
   Mặc định chỉ chấm validation. Chấm test cần cờ `--final`, và mỗi lần dùng ghi thêm một dòng vào `results/eta/test_log.md`.

Ngày lễ Phần Lan: danh sách cố định trong `configs/holidays_fi.json`, ghi nguồn. Không thêm thư viện.

## Nghiệm thu

- Test: không ngày nào nằm ở hai tập; B1 không đổi khi sửa dữ liệu validation; B2 không đổi khi sửa các bản ghi có `known_at > t0`; chỉ số đúng trên ví dụ tính tay.
- Mọi phương pháp được chấm trên **đúng cùng một tập mẫu**.
- Có cờ `--allow-few-days` để chạy thử trên mẫu nhỏ. Kết quả khi đó in kèm chữ "CHẠY THỬ" và không ghi vào `results/`.
