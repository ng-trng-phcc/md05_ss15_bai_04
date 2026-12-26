# Tài liệu chính thức

- [Prometheus configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/): `file_sd_configs` đọc nhóm target từ JSON/YAML; `refresh_interval` là fallback định kỳ, khác scrape và evaluation interval.
- [File-based discovery guide](https://prometheus.io/docs/guides/file-sd/): cấu hình trỏ tới file inventory; file cần được công cụ bên ngoài cập nhật, không tự liệt kê container.
- [HTTP API](https://prometheus.io/docs/prometheus/latest/querying/api/) và [query basics](https://prometheus.io/docs/prometheus/latest/querying/basics/): target API phân biệt target active và lịch sử series; có thể truy vấn tại timestamp cũ sau khi target bị loại.
- [Management API](https://prometheus.io/docs/prometheus/latest/management_api/): thay đổi main config cần reload ban đầu; các thay đổi file discovery sau đó không yêu cầu lifecycle reload.
- [Instrumentation](https://prometheus.io/docs/practices/instrumentation/): metric fixture phản ánh uptime và request thật của process lab.
- [Compose networking](https://docs.docker.com/compose/how-tos/networking/): backend dùng tên service nội bộ thay vì IP cá nhân có thể trùng tuyến mạng.

File discovery có thể phản ứng với sự kiện filesystem và có lần refresh định kỳ dự phòng. `__address__` là địa chỉ target; `__meta_filepath` là đường dẫn nguồn file discovery; nhãn group được áp dụng vào target. Thay label tạo identity chuỗi mới, không sửa nhãn lịch sử. Atomic rename trong cùng thư mục tránh người đọc thấy JSON đang ghi dở; bind mount cả thư mục để inode mới hiển thị trong container.
