# Thiết kế thăm dò sau lần chạy C4

Ngày 15/12/2026. Đã biết nhãn và kết quả lần trước. Không coi đây là xác nhận trên dữ liệu mới.

1. Tái tính phân vị 90 của bài báo theo dữ liệu đi kèm. Giữ riêng dữ liệu bài báo và dữ liệu quy ước lập trình.
2. Thử bỏ các trần thủ công. Đối chứng xếp theo churn thô và trần 300 cũ, dùng P90 theo phương pháp bài báo và thứ hạng phân vị giữa các giá trị bằng nhau. Giữ riêng từng kho, học mốc hoặc phân phối trên 10 kho khác rồi áp dụng cho kho giữ lại. Đây là đối chiếu chéo kho hồi cứu. Kiểm tra theo thời gian riêng, dùng các PR merge trước mốc chia chung của toàn mẫu, giữ các PR mở từ mốc đó về sau.
3. So trực tiếp các cách chuẩn hóa trên tập có C2 cũ (tăng độ phức tạp nhận thức). Giữ tỷ trọng 32:24 để cô lập ảnh hưởng chuẩn hóa. Trên toàn bộ PR, thử C2 mới là tổng cyclomatic của các hàm HEAD giao dòng thêm, tránh ghép hàm mơ hồ. Đo theo mã BE, gồm hàm lồng nhau và ưu tiên production. Không có hàm phù hợp cho tổng 0 và hiển thị cờ. Đây là biến thể đo phạm vi hàm, không ước lượng mức tăng và không tính fallback mã ngoài hàm của bài báo.
4. Đề xuất chính cho tập đầy đủ là trung bình hai thứ hạng phân vị C1 và C2 mới. Trọng số bằng nhau là quyết định minh bạch của thiết kế. Kiểm tra với tỷ trọng cũ, với C1 thô và C2 riêng. C3 chỉ hiển thị bằng chứng V1 theo file và quy tắc. C4 chỉ hiển thị lịch sử đã quan sát. Không đưa C3 hay C4 vào công thức xếp hạng. Không gán xác suất hoặc phân mức bằng điểm cắt.
5. AP trung bình đều theo kho có hai lớp là chỉ tiêu chính. Precision, Recall ở 10% và 20% làm tròn lên từng kho, phá hòa theo thời gian mở rồi số PR. Kiểm tra thêm phá hòa theo churn. Báo khoảng phân vị 95% của chênh lệch qua 20.000 lần lấy mẫu lại theo cặp ở cấp kho, seed 20261215. Mô tả kết quả đã tính, không huấn luyện lại trong các lượt lấy mẫu.
6. Nếu không có bằng chứng cải thiện so với churn, ưu tiên cách đơn giản hơn cho đề xuất và vẫn hiển thị các đại lượng còn lại. Không chọn theo mốc 70%.
