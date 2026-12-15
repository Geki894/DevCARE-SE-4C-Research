# Phạm vi nhãn tham chiếu V1 · DevCARE-SE

Ngày 15/12/2026. Khóa quy tắc trước lượt gán nhãn này. Đây là phân tích hồi cứu sau khi đã biết kết quả sàng lọc. Không coi là đăng ký trước một nghiên cứu độc lập.

**Câu hỏi nhị phân** — PR có làm tăng số vi phạm của ít nhất một quy ước trong cùng một file JS/TS và có vị trí của rule đó trên dòng thêm ở HEAD không?

- Mỗi đơn vị là một cặp BASE, HEAD của danh sách mù, chỉ đọc Git và mã hồ sơ. Không đọc điểm 4C, dữ liệu tác giả, kết quả DevCARE hay nhãn sàng lọc để quyết định nhãn. Không chạy mã trong PR.
- Giữ tập file .js, .jsx, .cjs, .mjs, .ts, .tsx còn ở HEAD đã thay đổi, gồm test. Loại các thư mục node_modules, .git, .next, .vite, dist, vendor, coverage, generated, build, out, .nuxt, storybook-static, .cache, .output, __fixtures__, fixtures, .turbo và tên file kết thúc .min.js, .d.ts hoặc .generated.<đuôi>. Không áp dụng cấu hình hay chỉ thị tắt lint riêng của kho. File mới có BASE trống. Dùng Git phát hiện đổi tên ở mức 50%, ghép với đường dẫn cũ. Bỏ file đã xóa.
- curly (all) đếm thân if, else, while, do-while, for, for-in và for-of không có khối ngoặc nhọn. Chấp nhận else if. Định vị tại phần đầu của thân lệnh.
- no-nested-ternary đếm biểu thức điều kiện có nhánh đúng hoặc sai là biểu thức ba ngôi khác sau bỏ ngoặc tròn. Không xét điều kiện lồng trong phần kiểm tra. Định vị tại đầu biểu thức ngoài.
- object-shorthand (properties) đếm thuộc tính tường minh trong object literal có khóa tĩnh và giá trị là định danh cùng tên, kể cả khóa chuỗi tương ứng. Không xét khóa tính động, method, destructuring hay thuộc tính đã rút gọn. Định vị tại đầu thuộc tính. Ngoại lệ do cú pháp đặc biệt cần rà soát.
- Với từng file và từng rule, ghi số ở BASE, HEAD và dòng thêm Git (-U0) chứa vị trí bắt đầu ở HEAD. Cờ 1 khi HEAD > BASE và có ít nhất một vị trí như trên. Gộp OR theo file rồi theo rule. Cờ 0 chỉ có nghĩa không thỏa phép đo đó. Không đồng nhất với sạch lỗi, không có vi phạm mới theo mọi định nghĩa, lỗi nghiệp vụ hoặc xác suất có bug.
- Nhãn kỹ thuật yêu cầu đủ file, đọc đủ hai phiên bản, phân tích thành công, không có mâu thuẫn chưa giải quyết về kết luận giữa các cách kiểm tra. Trường hợp không bảo đảm được ghi UNKNOWN, không dùng làm âm. Theo dõi riêng khả năng thay thế lỗi cũ bằng lỗi mới khi số lượng không tăng, mã di chuyển và thay đổi gián tiếp.
- Đối soát con người được lưu riêng. Nếu đo vi phạm mới theo ngữ cảnh, yêu cầu người đánh giá đọc độc lập trước khi xem kết quả máy, ghi vị trí ở cả hai phiên bản, phân xử bất đồng, giữ lại nhãn ban đầu. Không dùng hai lần chạy máy như hai người đánh giá.
- D được tính lại trong mô phỏng hồi cứu sau khi chốt nhãn, chỉ từ PR khác đã merge trước lúc mở PR đích, cùng tài khoản và kho. Dựng nhãn ngày nay không xác nhận nhãn đã sẵn có tại thời điểm lịch sử. Không dùng dữ liệu này để tự công bố độ chính xác của detector đã tham gia chọn mẫu.
