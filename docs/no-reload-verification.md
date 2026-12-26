# Xác minh không reload / restart

Sau reload ban đầu kích hoạt file SD và trước các thay đổi inventory, ghi nhận container ID, StartedAt, `process_start_time_seconds`, `prometheus_config_last_reload_success_timestamp_seconds`, volume và SHA-256 main config. Sau add/remove/label/restore, tất cả giá trị trùng nhau.

- Container: `0f37ac7fa356f3cbe486deb83309c238e1e3dcc53f8f1942d485cb99d41878f8`
- StartedAt: `2026-12-26T19:45:00.634214985Z`
- Process start: `1798314299.98`
- Reload timestamp: `1798314312.684524`
- SHA-256 main config: `67865035b966abb90437944f7f9d7ac3c18d42d88a91aa29e8a1c9f3562b3a5c`
- Volume: `rikkei-ss15-bai04_prometheus-data`

Kết quả chứng minh không có restart process/container hoặc reload cấu hình chính được quan sát trong cửa sổ nghiệm thu. Reload ban đầu xảy ra trước cửa sổ này. Dữ liệu before/after được lưu nguyên trong `evidence/no-reload-no-restart-verification.json`.
