# T3 – LightGBM và tốc độ trực tiếp

**Mục tiêu:** trả lời câu hỏi "tốc độ trực tiếp có giúp ETA không, và giúp bao nhiêu?"

**Thư viện:** thêm LightGBM.

## Việc cần làm

1. `src/eta/features.py`, chia thành ba nhóm bật/tắt được:
   - **Tĩnh:** k, khoảng cách còn lại, thời gian còn lại theo lịch, giờ (sin/cos, giờ Helsinki), loại ngày, tuyến, dự báo của B1.
   - **Trạng thái chuyến:** độ trễ hiện tại, thay đổi độ trễ trong 3 trạm gần nhất, tỉ lệ nhanh/chậm so với B1 từ đầu chuyến.
   - **Trực tiếp:** trên các đoạn phía trước, tỉ lệ `travel_s` / B1 của các xe vừa đi qua trong 15, 30, 60 phút với `known_at <= t0`; số xe quan sát được; số phút từ lần quan sát gần nhất.
2. `src/eta/train_lgbm.py`: dự báo **phần chênh so với B1**, không dự báo thẳng ETA. Mục tiêu MAE (`objective="l1"`). Chọn siêu tham số trên validation bằng tối đa 30 cấu hình, có early stopping, đặt seed.
3. Bảng ablation trên validation: chỉ tĩnh → + trạng thái chuyến → + trực tiếp, cạnh B0, B1, B2.
4. Khoảng dự báo: thêm hai mô hình phân vị 10% và 90%, báo cáo tỉ lệ thực tế rơi vào khoảng.
5. Lưu mô hình dạng văn bản của LightGBM kèm danh sách đặc trưng và ngày train.

## Nghiệm thu

- Test chống nhìn tương lai: xóa hoặc sửa mọi bản ghi có `known_at > t0` thì đặc trưng không đổi, với cả ba nhóm.
- Với dữ liệu train, đặc trưng dùng B1 phải tính theo kiểu ngoài mẫu (fold theo ngày), không để B1 đã thấy chính dòng đó. Có test.
- Đặc trưng tính theo lô và tính cho một xe đơn lẻ cho kết quả giống nhau (T5 sẽ dùng bản đơn lẻ).
- LightGBM thua baseline thì báo cáo đúng như vậy.
