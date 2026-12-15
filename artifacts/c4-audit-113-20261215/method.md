# Thiết kế đối chiếu kỹ thuật riêng

Mục tiêu là tái tạo phép đo V1 từ lịch sử Git, không giả lập người chấm. Danh sách 113 hồ sơ được giữ nguyên. Lượt kiểm tra còn áp dụng cho phần còn lại của 701 hồ sơ để đối chiếu độ ổn định, không phải tập kiểm định ngoài mẫu. Người thiết kế đã biết các số tổng hợp từ đợt trước.

1. Đọc mã hồ sơ và cặp SHA từ inputs.csv, ánh xạ thư mục tới Git bare. Chỉ đọc danh sách mẫu từ phiếu review-A/B ở giai đoạn đối chiếu. Không đọc nhãn V1, thông tin tác giả, điểm C4, tệp kết quả AST trước để tạo dự đoán.
2. Dựng danh mục tệp từ lệnh Git diff-tree, kiểm tra HEAD chỉ có đúng một cha là BASE. Đọc nội dung trực tiếp theo revision và đường dẫn. Dùng SWC 1.11.24 thực thi bằng WebAssembly. Không dùng ESLint, Babel, Oxc, TypeScript Compiler hay Tree-sitter trong lượt tính này. Không thực thi mã PR.
3. Áp dụng ba quy tắc và phạm vi đã khóa trong PROTOCOL.md V1. Điểm neo của biểu thức là token đầu tiên. Quyết định theo từng file khi số vị trí của rule tăng và có ít nhất một điểm neo trên dòng thêm. Nếu thiếu dữ liệu hoặc lỗi phân tích, ghi UNKNOWN. Khóa bảng kết quả trước khi ghép nhãn V1.
4. So sánh độ nhạy khi đổi thuật toán diff từ Myers sang Histogram. Đối chiếu thêm tình huống có mã mới thay thế vi phạm cũ, có tăng số lượng nhưng vị trí bắt đầu ở dòng không đổi. Không đổi nhãn V1 theo những phép kiểm phụ này.
5. Báo riêng số liệu của mẫu và toàn bộ danh sách. Không báo κ giữa người chấm, không coi mẫu đã được lựa chọn bằng công cụ là dữ liệu kiểm định detector độc lập. Không thay đổi phiếu mù hoặc dữ liệu gốc.
