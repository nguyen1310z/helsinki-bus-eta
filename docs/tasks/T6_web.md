# T6 – Web cho mạng lưới Helsinki

**Mục tiêu:** web dùng dữ liệu thật, chọn điểm thay vì gõ mã.

**Thư viện:** những gì đã có trong `frontend/package.json`.

## Việc cần làm

1. Trang chính: chọn A và B bằng gợi ý tên trạm, bấm trên bản đồ, hoặc vị trí hiện tại (hỏi quyền). Hiện các phương án từ `/plan` và vẽ đường đi.
2. Bản đồ trực tiếp: chọn **nhiều tuyến cùng lúc** từ danh sách có tìm kiếm, mỗi tuyến một màu, bấm trạm xem ETA kèm khoảng dự báo.
3. Trang đánh giá mô hình: đọc file JSON của T2/T3. Chưa có file thì ghi "Chưa có kết quả", không hiện số mẫu.
4. **Bỏ chế độ tự mô phỏng xe** (`local-dataset`). Mất kết nối thì báo rõ và hiện lần cập nhật cuối.
5. Bỏ khỏi menu các trang chỉ có ở bản BTL: dự báo khách, benchmark Spark, heatmap khách. Đổi `route_id` sang chuỗi trong kiểu dữ liệu.
6. Ghi nguồn "© HSL, CC BY 4.0" và OpenStreetMap.

## Nghiệm thu

- `npm run build` không lỗi.
- Dùng được bằng bàn phím và trên màn hình rộng 380 px.
- Ảnh chụp trong PR: tìm được đường, không có đường, mất kết nối, đang tải, bản trên điện thoại.
