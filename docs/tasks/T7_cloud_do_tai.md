# T7 – Đóng gói và đo tải nhiều người dùng

**Mục tiêu:** một lệnh là chạy được trên máy chủ nhỏ, và biết hệ thống chịu được bao nhiêu người.

## Việc cần làm

1. `deploy/Dockerfile.api`, `deploy/Dockerfile.web`, `deploy/docker-compose.yml`: API, web và Caddy (HTTPS tự động). Không chạy bằng root, có healthcheck, có giới hạn RAM. Cấu hình qua biến môi trường. Không có mật khẩu mặc định.
2. CORS chỉ cho domain của web; giới hạn tần suất cho `/plan`.
3. GitHub Actions: chạy test và build khi có PR. **Không** tự triển khai.
4. `loadtest/k6.js`: trộn 70% xem ETA, 20% xem xe, 10% tìm đường; tăng dần 10 → 50 → 100 → 200 người dùng ảo. Chỉ bắn vào máy cục bộ hoặc máy chủ của Nguyên, địa chỉ phải truyền vào, không có mặc định. Không bắn vào HSL.
5. `docs/deploy.md`: từng bước cho người chưa từng triển khai, gồm cách tắt và ước tính chi phí. Agent không tạo tài khoản hay mua dịch vụ.

## Nghiệm thu

- `docker compose -f deploy/docker-compose.yml up` chạy được ở chế độ phát lại với mẫu dữ liệu.
- Báo cáo đo tải: p50, p95, tỉ lệ lỗi, RAM, CPU ở từng mức, và cấu hình máy đo. Nêu điểm nghẽn đầu tiên. Mục tiêu p95 < 500 ms ở 100 người dùng; không đạt thì ghi đúng như vậy.
