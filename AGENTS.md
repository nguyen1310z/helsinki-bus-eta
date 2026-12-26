# Hướng dẫn cho agent viết code

Project dự báo thời gian xe buýt tới trạm (ETA) trên dữ liệu thật của Helsinki (HSL). Chủ project: Nguyên, sinh viên năm 3, sẽ phải tự giải thích code này khi phỏng vấn. Người review: Nguyên và một AI khác.

Đọc trước khi làm: `README.md`, `docs/du_lieu_hsl.md`, và đúng một file đề bài trong `docs/tasks/`.

## Bối cảnh cần biết

- Bản BTL cũ bị trừ điểm vì **inverse crime** (học và chấm trên dữ liệu do chính bộ giả lập sinh ra), thiếu tập validation, và đo khoảng cách bằng Haversine thay vì theo lộ trình. Project này tồn tại để sửa ba lỗi đó. Đừng lặp lại.
- Code trong `src/processing`, `src/ml`, `src/backend`, `frontend`, `src/ingestion/*.py` là bản BTL, dùng schema TP.HCM. Code mới đặt trong `src/eta/` và `src/ingestion/hsl/`. Chỉ sửa code cũ khi đề bài yêu cầu.

## Luật bắt buộc

1. **Không bịa số liệu.** Dữ liệu tự sinh chỉ được dùng trong unit test. Không ghi MAE, R² hay biểu đồ tính từ dữ liệu tự sinh hoặc từ `tests/data/hsl_sample` vào README, `results/` hay mô tả PR như thể là kết quả. Chưa có dữ liệu thì ghi "chưa chạy trên dữ liệu đầy đủ".
2. **Không nhìn thấy tương lai.** Đặc trưng cho một dự báo tại thời điểm `t0` chỉ được dùng bản ghi có `received_at <= t0` (dữ liệu trực tiếp) hoặc thuộc tập train (thống kê lịch sử). Mỗi đặc trưng mới phải có test chứng minh điều này.
3. **Tập test bị khóa.** Chọn mô hình và siêu tham số chỉ trên validation. Không in kết quả test trong lúc tinh chỉnh.
4. **Khoảng cách đo theo `shapes.txt`**, không dùng đường chim bay giữa hai trạm.
5. **Không đụng tới** `data/`, `results/`, `src/ml/artifacts/`, lịch sử git, tag `btl-co3137`. Không commit dữ liệu gốc, khóa hay mật khẩu.
6. **Một đề bài = một nhánh = một PR.** Không làm thêm ngoài đề. Thấy lỗi ngoài phạm vi thì ghi vào mô tả PR.
7. Không tự thêm thư viện ngoài danh sách đề bài cho phép.
8. Test đang có mà hỏng thì sửa code, không sửa hay xóa test để cho qua.

## Bẫy trong dữ liệu

- `route`, `stop` là **chuỗi** (có tuyến chứa chữ cái, mã trạm có thể có số 0 ở đầu). Không ép sang số.
- `tst`, `received_at`, `ttarr`, `ttdep` là UTC. Đặc trưng giờ trong ngày phải đổi sang `Europe/Helsinki`, có đổi giờ mùa hè.
- `oday` là ngày khai thác, kéo sang rạng sáng hôm sau. `start` là giờ đồng hồ 24h, còn GTFS dùng giờ có thể vượt 24:00.
- `dir` 1/2 của HFP ứng với `direction_id` 0/1 của GTFS.
- Không dùng `trip_id` để ghép giữa hai bản GTFS khác ngày.
- Có thể có hai xe chạy cùng một chuyến: khóa chuyến phải kèm `topic_oper` và `veh`.
- Một trạm có thể thiếu `arr` hoặc `dep`, hoặc bị lặp. Đếm và báo cáo số dòng bị loại, không loại âm thầm.
- Bộ gom có lúc mất mạng: khoảng trống không có nghĩa là xe không chạy.

## Lệnh

```
pip install -r requirements-dev.txt
python -m pytest -q tests/unit/test_hsl_collector.py tests/unit/test_hsl_sample.py tests/eta
```

Không có mạng tới HSL trong môi trường agent. Dùng `tests/data/hsl_sample` (mẫu cắt từ dữ liệu thật); nếu thư mục này chưa có thì dừng ở phần test bằng dữ liệu tự sinh và nói rõ trong PR.

## Phong cách

- Python 3.11+, hàm nhỏ, có type hint. Docstring và chú thích bằng tiếng Việt, chỉ giải thích *vì sao*.
- Code đơn giản hơn code thông minh: chủ project phải giải thích được từng phần.

## Mô tả PR phải có

1. Đã làm gì, theo từng tiêu chí nghiệm thu trong đề (đạt / chưa đạt).
2. Lệnh đã chạy và kết quả nguyên văn.
3. Giả định đã đặt ra và chỗ chưa chắc.
4. Mục "Giải thích cho Nguyên": 5–10 dòng về ý tưởng chính, viết cho người chưa đọc code, kèm 3 câu hỏi phỏng vấn có thể gặp và câu trả lời.
