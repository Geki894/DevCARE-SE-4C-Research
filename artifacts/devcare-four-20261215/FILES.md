# Phân tích bổ sung sau kết quả cấp PR

Một PR có thể chứa nhiều vị trí cùng loại nên lần thử thứ hai dùng tần suất trên vị trí thay vì trên PR. Mỗi vị trí là một nút cú pháp ở HEAD có dòng bắt đầu được thêm. Tử số lịch sử là số vị trí từng trùng bằng chứng V1 của cặp file và rule đủ điều kiện, mẫu số là số vị trí có thể kiểm tra. Dùng (k+1)/(n+2) và thử riêng với tác giả và cả kho. Chỉ dùng PR merge trước.

Ước lượng số vị trí cần chú ý trong file bằng tổng số vị trí từng rule nhân tần suất lịch sử tương ứng. Chọn file có tổng cao nhất. Đối chiếu với dùng lịch sử cả kho, số vị trí và số dòng thay đổi trên file. Khi bằng nhau ưu tiên số dòng thay đổi lớn hơn rồi đường dẫn. Đánh giá xem file đầu có V1 dương trên PR có ít nhất hai file ứng viên và có nhãn dương. Báo cả số thắng và thua.

Để thử trong công thức 4C, lấy 1 trừ tích (1 − tần suất) mũ số vị trí theo từng rule. Đây là chỉ số có chặn tự nhiên theo giả định độc lập mạnh, không dùng như xác suất. So trực tiếp với phiên bản cùng cấu trúc dùng lịch sử cả kho. Các kiểm tra này là thăm dò bổ sung, không thay thế phép so sánh chính.
