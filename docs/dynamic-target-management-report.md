# Kết quả cập nhật động

Sau một reload kích hoạt ban đầu, có hai target UP và nhãn `env=production`. backend-03 chạy và endpoint thật hoạt động nhưng chưa được Prometheus liệt kê trước khi sửa file. Sau cập nhật atomic, quan sát target thứ ba sau 1.506s và UP sau 4.517s; khoảng poll 0.5s, vì vậy đây là độ trễ quan sát tính từ khi lệnh cập nhật trả về, không phải thời gian sự kiện filesystem chính xác; thời điểm trước/sau lệnh và timestamp sau atomic replace đều được ghi lại.

Xóa backend-02 khỏi file: quan sát loại khỏi active targets sau 2.007s, trong khi endpoint của backend-02 vẫn hoạt động. Truy vấn tại timestamp trước khi xóa vẫn trả mẫu lịch sử `up=1`; loại target khỏi discovery không xóa TSDB. Tách backend-03 vào group riêng thêm `region=lab`; target còn lại không có nhãn này, truy vấn `up{job="microservices",env="production",region="lab"}` thành công. Nhãn mới tạo series identity mới, không sửa dữ liệu cũ.

Khôi phục hai target đầu bằng atomic update, xác nhận cả hai UP rồi mới dừng backend-03. Không gọi reload hoặc restart Prometheus trong cửa sổ cập nhật. Chi tiết JSON và timestamps trong `docs/evidence/`.
