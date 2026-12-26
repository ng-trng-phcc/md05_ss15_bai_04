# Session 15 — Bài 04: Prometheus file-based service discovery

Quản lý inventory target trong `targets.json`, thay vì sửa danh sách target trong `prometheus.yml` mỗi khi scale. Lab dùng Docker rootless và Prometheus v3.5.0, ba backend Node.js giáo dục với metric request và uptime thực của fixture, network và volume riêng. `env=production` chỉ là nhãn bài tập, không phải dữ liệu production.

Cấu hình static gốc được giữ trong [docs/legacy/prometheus.yml](docs/legacy/prometheus.yml):

```yaml
scrape_configs:
  - job_name: 'microservices'
    static_configs:
      - targets:
          - '10.0.0.51:8080'
          - '10.0.0.52:8080'
```

Câu trả lời theo đề là:

```yaml
scrape_configs:
  - job_name: 'microservices'
    file_sd_configs:
      - files:
          - /etc/prometheus/targets.json
```

```json
[
  {
    "targets": ["10.0.0.51:8080", "10.0.0.52:8080"],
    "labels": {"env": "production"}
  }
]
```

Hai địa chỉ minh họa được giữ nguyên trong [reference](docs/reference/targets.json), không truy cập trên mạng người dùng. Lab thực thi dùng DNS `backend-01:8080`, `backend-02:8080` và `backend-03:8080` trên mạng Compose riêng.

```text
Công cụ cập nhật inventory → targets.json → file_sd_configs → Prometheus → backend
```

Sau **một reload ban đầu** để thay static config bằng file SD, Prometheus tự reconcile thay đổi inventory nhờ theo dõi filesystem và refresh định kỳ dự phòng. File SD không tự liệt kê container: vẫn cần một producer cập nhật file. Refresh discovery, chu kỳ scrape và evaluation là các lịch khác nhau. Atomic replace cùng thư mục tránh đọc JSON đang ghi dở, và bind mount cả thư mục cho phép container nhìn thấy inode mới.

Trong thử nghiệm thực: ban đầu hai target UP; backend-03 chạy nhưng chưa được discover. Cập nhật JSON làm target thứ ba xuất hiện sau khoảng 1.506s và UP sau 4.517s; số đo là thời điểm quan sát, bước poll 0.5s. Xóa backend-02 khỏi inventory trong khi container vẫn chạy; mẫu lịch sử của nó vẫn truy vấn được. Thêm `region=lab` cho riêng backend-03 được phản ánh trong target và PromQL. Khôi phục hai target đầu; container ID, StartedAt, process start, volume, main config SHA-256 và reload timestamp không đổi xuyên suốt các cập nhật động.

## So sánh và automation

| Thao tác | Static config | File discovery |
|---|---|---|
| Add/remove hoặc đổi label | Sửa main config | Sửa inventory |
| Kích hoạt main config | Thường cần reload; không nhất thiết restart | Không cần reload cho thay đổi inventory |
| Automation | Gắn với main config | Producer độc lập cập nhật file |
| Tự liệt kê container | Không | Không |

Một workflow mở rộng có thể nhận sự kiện deployment → tạo inventory → validate → atomic replace → Prometheus reconcile. Không cần Docker socket hay một watcher liên tục trong lab này.

Cấu hình lab đầy đủ trong [prometheus/prometheus.yml](prometheus/prometheus.yml):

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s
scrape_configs:
  - job_name: microservices
    file_sd_configs:
      - files:
          - /etc/prometheus/targets.json
        refresh_interval: 15s
  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]
``` Cấu hình gốc hợp lệ nhưng khó quản lý inventory động.

## Chạy lại

```bash
export DOCKER_HOST=unix:///run/user/1000/docker.sock
docker compose -p rikkei-ss15-bai04 up -d
./scripts/verify-service-discovery.sh
docker compose -p rikkei-ss15-bai04 stop
```

Chờ hai target UP trước khi chạy kiểm tra. Script `update-targets.py` hỗ trợ `add`, `remove`, `list`, `set-label`, `restore-initial` và chỉ cho phép ba địa chỉ lab. `verify-service-discovery.sh` không reload/restart Prometheus trong cửa sổ động, tự khôi phục inventory kể cả khi lỗi. Volume được giữ lại sau stop.

Xem [nghiên cứu](docs/research-notes.md), [kiến trúc](docs/file-service-discovery-architecture.md), [kết quả động](docs/dynamic-target-management-report.md), [không reload](docs/no-reload-verification.md), [bảng xác minh](docs/verification-results.md) và [lệnh](homework/session_15/exercise_04/linux_commands.txt). 15 ảnh terminal do người dùng chọn vùng bằng `grim`/`slurp` được lưu cùng [SHA-256](homework/session_15/exercise_04/SHA256SUMS).

## Bằng chứng thực tế

![Cấu hình file SD](homework/session_15/exercise_04/02_file_sd_prometheus_configuration.png)

![Target thứ ba được discover](homework/session_15/exercise_04/09_third_target_automatically_discovered.png)

![Không reload](homework/session_15/exercise_04/14_no_configuration_reload_verified.png)

Các ảnh: [01](homework/session_15/exercise_04/01_original_static_target_configuration.png), [02](homework/session_15/exercise_04/02_file_sd_prometheus_configuration.png), [03](homework/session_15/exercise_04/03_targets_json_production_labels.png), [04](homework/session_15/exercise_04/04_prometheus_configuration_validation.png), [05](homework/session_15/exercise_04/05_initial_two_discovered_targets.png), [06](homework/session_15/exercise_04/06_prometheus_service_discovery_metadata.png), [07](homework/session_15/exercise_04/07_third_backend_started.png), [08](homework/session_15/exercise_04/08_targets_json_dynamic_addition.png), [09](homework/session_15/exercise_04/09_third_target_automatically_discovered.png), [10](homework/session_15/exercise_04/10_three_healthy_microservices_targets.png), [11](homework/session_15/exercise_04/11_target_removed_automatically.png), [12](homework/session_15/exercise_04/12_dynamic_target_label_update.png), [13](homework/session_15/exercise_04/13_prometheus_process_unchanged.png), [14](homework/session_15/exercise_04/14_no_configuration_reload_verified.png), [15](homework/session_15/exercise_04/15_service_discovery_verification_passed.png).
