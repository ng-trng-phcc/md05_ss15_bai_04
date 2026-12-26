# Bảng xác minh

| Kiểm tra | Quan sát thực | Kết quả |
|---|---|---|
| Static baseline | Hai target backend UP | PASS |
| Config và JSON | promtool thành công; JSON hợp lệ; file_sd active | PASS |
| Ban đầu | Hai target UP, env=production, metadata file path | PASS |
| Backend 03 trước add | Chạy và endpoint thật; chưa được discover | PASS |
| Add | Ba target UP; discover 1.506s, UP 4.517s | PASS |
| Remove | Hai target; backend-02 vẫn chạy; lịch sử `up=1` | PASS |
| Label | `region=lab` chỉ backend-03, PromQL trả mẫu | PASS |
| Restore | Hai target ban đầu UP | PASS |
| Không reload/restart | Container, StartedAt, process, reload timestamp, config SHA và volume không đổi | PASS |
| JSON trùng | Script từ chối, inventory không đổi | PASS |
| Ảnh | 15 ảnh thật, SHA-256 đã đối chiếu | PASS |
