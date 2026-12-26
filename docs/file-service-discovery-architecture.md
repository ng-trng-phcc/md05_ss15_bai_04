# Kiến trúc file discovery

Project riêng gồm Prometheus v3.5.0 và ba backend fixture Node.js, dùng network và volume riêng; backend-03 chỉ chạy trong phép thử scale-up. Mỗi process cung cấp `backend_info`, uptime và counter request thực. Nguồn backend phỏng theo commit SS15 bài 02 `5d87262268e90b89c9ca5045d0c16cfcaac7a8aa`, thêm nhãn service; không kết nối production. Pattern DNS tham khảo bài 01 `ad1dd7f9d6ebaf098aef8a23c36bb63783ede50f`; bài 03 `b255df21f84bc60356cb0d89775647ee636d00e4` được kiểm tra riêng.

`file_sd_configs` đọc `/etc/prometheus/targets.json`, một mảng nhóm gồm `targets` và `labels`; `env=production` ở đây chỉ là nhãn bài tập. Lab dùng `backend-01:8080` và `backend-02:8080` qua DNS Docker, còn địa chỉ đề bài chỉ nằm trong reference và không bị truy cập. Thay static_configs bằng file_sd trong main config cần một reload ban đầu. Sau đó producer phải ghi inventory mới; Prometheus tự theo dõi file, không tự tìm container. Refresh discovery, scrape và evaluation là ba chu kỳ khác nhau.

`scripts/update-targets.py` giới hạn ba địa chỉ lab, từ chối trùng và nhãn không hợp lệ, ghi file tạm cùng thư mục, flush/fsync, kiểm tra rồi `os.replace`; dữ liệu hợp lệ khác được giữ khi add/remove/set-label. Nhóm ban đầu được khôi phục sau thử nghiệm.
