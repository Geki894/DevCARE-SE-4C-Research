# DevCARE-SE · Mở rộng phạm vi coding convention

Ngày 15/12/2026. **Có thể chạy thử hồi cứu. Chưa đủ bằng chứng độc lập để chốt C4.** Toàn bộ thử nghiệm đặt ngoài BE và FE.

## Phạm vi đề xuất để gán nhãn

Áp dụng một bộ quy ước thống nhất cho JS và TS. Bộ này đo sự tuân thủ quy ước do nhóm nghiên cứu đề xuất. Chưa chứng minh từng kho đã bắt buộc các quy ước đó trong quá khứ.

| Rule | Tiêu chí | Số PR có tín hiệu trong 263 PR chạy thử |
|---|---|---:|
| [curly](https://eslint.org/docs/latest/rules/curly) | Dùng khối lệnh có ngoặc nhọn cho nhánh và vòng lặp, chế độ all, chấp nhận else if | 162 |
| [no-nested-ternary](https://eslint.org/docs/latest/rules/no-nested-ternary) | Tránh toán tử ba ngôi nằm trực tiếp trong một nhánh của toán tử ba ngôi khác | 125 |
| [object-shorthand](https://eslint.org/docs/latest/rules/object-shorthand) | Viết gọn thuộc tính khi khóa và biến trùng tên, chỉ xét chế độ properties | 8 |

[Đếm theo PR](review-queue.json) có chồng lặp giữa các rule. Cả ba kiểm tra được từ cú pháp trên hai ngôn ngữ, có thể trỏ tới dòng cụ thể và không cần suy luận nghiệp vụ. [Nghiên cứu TSE về ESLint](https://pure.tudelft.nl/ws/portalfiles/portal/46810031/tse_js.pdf) cung cấp cơ sở thực nghiệm về việc sử dụng linter và quy ước trong dự án JS, gồm curly. [Airbnb §15.6](https://github.com/airbnb/javascript#control-statements--nested-ternaries) và [§3.4](https://github.com/airbnb/javascript#objects--shorthand) là nguồn quy ước thực hành. Đây là cơ sở chọn tiêu chí đo. Không có kết luận rằng tổ hợp này dự báo bug, rằng ba rule có cùng mức độ nghiêm trọng hoặc rằng ownership thấp làm tăng vi phạm.

## Kết quả và giới hạn

[Danh sách PR gốc](../c4-14rules-20261215/screen.csv) → [kiểm tra các nhóm rule](comparisons.csv) → [tổng hợp](pilot.json) → [dữ liệu theo PR](pilot.csv) → [vị trí cần đối soát](locations.csv).

- Trong 545 PR có tệp thuộc phạm vi, 506 PR đủ dữ liệu cho phép so sánh mới. 39 PR thiếu dữ liệu hay lỗi phân tích được để trống. Trong 506 PR có 212 PR có tín hiệu và 294 PR không có tín hiệu. Tiêu chí hoàn tất riêng cho quét cú pháp khác tiêu chí của lần thử 14 rule có xác minh kiểu.
- Giữ 263 HEAD riêng có dữ liệu để tính thử A/B/C và mô phỏng D theo thứ tự thời gian, gồm 175 có tín hiệu và 88 không có tín hiệu. ESLint và chương trình riêng đọc cây cú pháp Babel khớp theo rule, file và dòng trên tập này. Hai chương trình dùng chung nội dung Git, hunk và tiêu chí so sánh. Sự trùng khớp kiểm tra khả năng tái lập, chưa cho biết độ chính xác so với đánh giá độc lập.
- BE và FE đóng góp 218/263 PR của 4 tài khoản, gồm 168/175 PR có tín hiệu. Ngoài hai kho có 45 PR, 7 có tín hiệu và 38 không có tín hiệu. Chỉ 2 tài khoản ngoài nhóm có cả hai loại kết quả. Chưa xác nhận các kho công khai là nhóm sinh viên. Không dùng mẫu gộp để suy rộng cho sinh viên.
- Sàng lọc thêm [các rule ESLint](es-rules.csv), [các quy ước khác](extra-rules.csv) và [nhóm có rule đặc thù TypeScript](profile.json). Thêm eqeqeq không tăng số PR có tín hiệu trong 263 PR. Nhóm có rule đặc thù TypeScript chỉ có một PR có tín hiệu ngoài BE/FE trong tập mô phỏng. Chọn phạm vi sau khảo sát là quyết định thăm dò, cần kiểm định trên nhóm mới.
- Đối chiếu [CI sẵn có](../c4-14rules-20261215/ci-evidence.json) và [các job lỗi đọc được khi kiểm tra thêm workflow công khai](publiclint.json). Không thu được bằng chứng có đủ hai lớp theo cùng phạm vi và lịch sử nhãn từ các nguồn này. Không suy ra PR sạch từ CI thành công hoặc thiếu bình luận. Trong lần dò công khai, một số truy vấn GitHub bị giới hạn và một số lần chạy không có bước lỗi đọc được.

## Cách đo và bước tiếp theo

Mỗi file phải tăng số chẩn đoán của một rule so với BASE và có chẩn đoán thuộc rule ấy ở dòng thêm trong HEAD. Phép sàng lọc có thể bỏ sót trường hợp sửa một lỗi cũ rồi thêm lỗi khác cùng rule hoặc ghép nhầm lỗi di chuyển. Không tự động coi tín hiệu là vi phạm đã xác nhận. Giữ cả tệp test, chạy bộ quy ước cố định không dùng cấu hình và chỉ thị tắt lint của từng kho. Dữ liệu gốc chủ yếu là phiên bản gần merge, riêng BE lấy HEAD từ CI có BASE là tổ tiên. Không đồng nhất với bản đầu sẵn sàng review.

Dùng người mở PR. Với từng file cũ, t là số commit của người này, n là tổng số commit, w là số dòng thêm và xóa, tối thiểu 1. [Lịch sử từng file](ownership.json) xét commit không phải merge truy cập được từ BASE, bỏ trường hợp thiếu ánh xạ tác giả, thiếu lịch sử hay có commit liên quan từ lúc mở PR trở đi. A là trung bình có trọng số w của 1/(1+t). B là 1 trừ trung bình t/n. C là số PR cùng người cùng kho mở trước mốc đánh giá. D_replay dùng tỷ lệ PR có tín hiệu trong những PR trước cùng người cùng kho đã merge hoặc hoàn thành CI trước mốc đó. Nhãn được dựng lại hiện nay. Không thể khẳng định D đã có tại thời điểm review. Chưa so sánh độ chính xác của các công thức.

Đề xuất thống nhất bộ quy ước với giảng viên trước khi lấy mẫu mới. Thu liên tiếp PR của các nhóm sinh viên ngoài DevCARE ngay lúc sẵn sàng review, lưu BASE, HEAD và thời điểm nhãn được xác nhận. Hai người đánh giá độc lập, ẩn điểm và kết quả máy, kiểm tra toàn bộ phần thay đổi theo từng rule kể cả khi không có cảnh báo. Phân xử bất đồng. Để thiếu dữ liệu là UNKNOWN. Chỉ dùng nhãn đã có trước mỗi lần review cho D. Giữ riêng nhóm kiểm định chưa tham gia chọn rule. So sánh 3C với 3C cộng từng C4 trên cùng PR và cùng ngân sách review, báo cáo độ bất định theo nhóm. Chưa có bằng chứng đủ để ấn định cỡ mẫu chính thức.

Tái kiểm từ thư mục này bằng Python -B với [audit.py](audit.py), [verify.py](verify.py), [check.py](check.py). Dữ liệu quét ban đầu do [readpairs.py](readpairs.py), [gitpairs.py](gitpairs.py) và [more.py](more.py) sinh. [extra.cjs](extra.cjs) chạy hai cách kiểm tra trên cùng diff Git. Các tệp chi tiết có ID băm vẫn có thể liên kết lại với PR, chỉ dùng tổng hợp khi công bố.
