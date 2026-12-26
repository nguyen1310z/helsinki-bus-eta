# Danh sách việc giao cho Codex

| Đề | Việc | Cần trước | Trạng thái |
|---|---|---|---|
| [T1](T1_ghep_chuyen.md) | Ghép dữ liệu thành đoạn trạm → trạm | Mẫu dữ liệu | Chưa làm |
| [T2](T2_danh_gia_baseline.md) | Bộ đánh giá và baseline | T1 | Chưa làm |
| [T3](T3_lightgbm_live.md) | LightGBM + tốc độ trực tiếp | T2 | Chưa làm |
| [T4](T4_tim_chuyen.md) | Tìm chuyến A → B (API) | Mẫu dữ liệu | Chưa làm |
| [T5](T5_dich_vu_truc_tiep.md) | Dự báo trực tiếp | T3 | Chưa làm |
| [T6](T6_web.md) | Web cho mạng lưới Helsinki | T4, T5 | Chưa làm |
| [T7](T7_cloud_do_tai.md) | Đóng gói, đo tải nhiều người dùng | T6 | Chưa làm |

T1 và T4 làm song song được. Từ T2 trở đi làm lần lượt, PR trước merge xong mới giao đề sau.

## Câu lệnh giao việc

Chỉ đổi số đề:

> Đọc AGENTS.md và docs/tasks/T1_ghep_chuyen.md, rồi làm đúng đề đó. Trước khi viết code, nêu kế hoạch ngắn và các điểm chưa rõ. Làm xong thì chạy test, tự đối chiếu từng tiêu chí nghiệm thu, rồi mở PR theo mẫu trong AGENTS.md.

## Câu lệnh khi có góp ý review

> Sửa PR theo các góp ý dưới đây. Mỗi góp ý trả lời: đã sửa thế nào, hoặc vì sao không sửa. Không thay đổi gì ngoài các góp ý. Chạy lại test.
