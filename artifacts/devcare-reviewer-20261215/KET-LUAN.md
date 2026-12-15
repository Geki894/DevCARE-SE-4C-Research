# DevCARE-SE · C4 giúp reviewer làm gì?

**Kết luận ngày 15/12/2026.** Giữ phép cộng 4C trong nghiên cứu. Nên dùng dữ liệu lịch sử của C4 để dẫn reviewer từ một quy tắc đã xác nhận ở PR hiện tại đến lần xuất hiện trước trong PR cùng người mở. Chưa có bằng chứng để ưu tiên cảnh báo theo điểm C4 thay cho thứ tự thông thường. Chưa đo thời gian làm việc hoặc chất lượng nhận xét của người thật.

[Mở bản thử 629 PR](reviewer.html) · [Kế hoạch trước lượt chạy](PROTOCOL.md) · [Kết quả tra cứu](lookup.csv) · [Số bước review](summary.csv) · [Chênh lệch từng cặp](paired.csv)

## 1. Giá trị kiểm chứng được của ngữ cảnh tác giả

Câu hỏi sau khi thấy một vi phạm là “Lần gần nhất quy tắc này xuất hiện trong PR do cùng tài khoản mở ở kho này là khi nào, ở file nào?”. Mỗi yêu cầu gồm một PR hiện tại và một rule dương V1. Chỉ lấy PR đã merge trước thời điểm mở PR hiện tại. Có thể dẫn tới file khác. Tài khoản mở PR không đồng nghĩa với tác giả từng dòng. Không khẳng định cùng một lỗi lặp lại hay sinh viên từng được nhắc.

| Mẫu | PR dương | Có ít nhất một dẫn chứng | Có dẫn chứng cho mọi rule dương | Yêu cầu có dẫn chứng / tổng yêu cầu |
|---|---:|---:|---:|---:|
| 629 PR chính | 269 | 250 | 235 | 330/367 |
| 69 PR được chọn theo ngân sách 10% | 63 | 58 | 49 | 88/104 |
| 189 PR trong lát cắt thời gian | 90 | 90 | 88 | 118/120 |
| 105 PR hai kho phụ | 25 | 22 | 19 | 27/33 |

Trong 330 yêu cầu có dẫn chứng, nếu chỉ lấy lần xuất hiện gần nhất của rule trong toàn kho, 189 lần trả về đúng PR cần tìm và 141 lần dẫn tới người mở khác. Lọc theo tài khoản giải quyết được sự khác biệt này theo đúng định nghĩa nhiệm vụ. Đây là đối chứng tra cứu, không suy ra độ chính xác của điểm rủi ro.

**Mô phỏng tra cứu trên 250 PR có dẫn chứng.** Duyệt ngược từng PR trước của cùng tài khoản theo thời điểm merge. Một lần mở được xem hết các rule của PR đó. Dừng khi đã tìm thấy các rule thực sự có tiền lệ, tức cho cách duyệt ngược biết trước rule nào không cần tìm. Tra theo chỉ mục chỉ cần mở các PR được trỏ tới. Cả hai cách chỉ tính một lần cho cùng PR lịch sử trong mỗi PR đang review.

- Duyệt ngược cần 800 lượt mở hồ sơ. Tra theo chỉ mục cần 301 lượt. Giảm 499/800 = 62,4% lượt mở theo giả định này. Có 144/250 PR giảm số lượt. Chênh lệch chỉ đến từ cách truy xuất lịch sử. Công thức vô hướng C4 không tự tạo ra mức giảm đó.
- Không tính chi phí tạo chỉ mục, thao tác đọc từng file hay thời gian hiểu quy tắc. Nếu công cụ đã có chức năng lọc theo tài khoản và rule tương đương, không thể giả định mức giảm này còn giữ nguyên.
- Đây là tra cứu sau khi phát hiện rule. Nếu muốn xác nhận cả trường hợp không có dẫn chứng bằng cách duyệt hết lịch sử, số hồ sơ duyệt ngược là 1.108 trên 269 PR. Kết luận chính dùng cách so sánh thận trọng hơn là 800 với 301.

[Chi tiết từng PR](lookup-pr.csv) · [PR, rule, thời gian và dòng code](previous.csv) · [Đối chiếu ESLint và Babel](trace-check.csv). Cả 330 cặp có liên kết đã được đối chiếu lại ở cả hai đầu bằng các bản ghi sàng lọc theo rule, đường dẫn và dòng. Đây là các bộ phân tích đã tham gia sàng lọc. Chưa có hai người đánh giá độc lập.

**Ví dụ mở sẵn trên phiếu.** F09 PR #190 có điểm 4C 0,725320, hạng 9/108. Với curly, phiếu dẫn về PR #188. Với object-shorthand, phiếu dẫn về PR #164 ở vị trí thứ bảy trong lịch sử. Mở hai hồ sơ được liên kết thay vì duyệt bảy hồ sơ. Liên kết ghim theo HEAD và số dòng của từng PR. Ví dụ minh họa đã được chọn sau khi xem kết quả.

## 2. Điểm C4 có giúp tìm đúng nơi cần xem sớm hơn?

Giữ nguyên [điểm số và thứ tự PR đã khóa](../devcare-c4-context-20261215/decision.csv), S = 0,32 C1 + 0,24 C2 + 0,18 C3 + 0,26 C4. C4 = L/(1+L), L = tổng số vị trí từng rule nhân tần suất lịch sử đã làm trơn. Sắp xếp file bằng phần đóng góp của từng file vào L. Thay tần suất tác giả bằng tần suất cả kho là đối chứng chính để tách lợi ích cá nhân hóa. Không sắp lại danh sách PR giữa các lần đo.

Xét 212 PR dương có ít nhất hai file chứa vị trí ứng viên. Reviewer giả lập mở theo thứ tự gợi ý, trong file xem theo dòng, cột, rule. Dừng ở vị trí V1 đầu tiên. Tính cả bước gặp kết quả. Vị trí là bộ file, rule, dòng, cột. Một dòng có thể chứa nhiều vị trí.

| Thứ tự file | File trúng đầu tiên / 212 | File mở trung bình | Vị trí xem trung bình |
|---|---:|---:|---:|
| C4 tác giả | 169 | 1,500 | 26,00 |
| Lịch sử cả kho | 168 | 1,476 | 25,35 |
| File có nhiều dòng thay đổi trước | 142 | 1,811 | 35,66 |
| Nhiều vị trí cú pháp trước | 146 | 1,717 | 39,26 |
| Đường dẫn tăng dần | 71 | 3,009 | 34,83 |

- So với lịch sử kho, tác giả cần ít file hơn ở 7 PR, bằng ở 199 và nhiều hơn ở 6. Tổng cộng 318 lượt thay vì 313. Chênh lệch trung bình theo chiều số file tiết kiệm là −0,024, khoảng bootstrap 95% [−0,066, +0,017]. Kết quả trúng ngay file đầu cao hơn một PR nhưng tổng số lượt mở lại cao hơn. Chưa chứng minh lợi ích riêng của cá nhân hóa trong nhiệm vụ này.
- So với churn, giảm trung bình 0,311 file [0,094, 0,634] và 9,66 vị trí [5,04, 15,40]. Trên 22 PR dương nhiều file của hai kho phụ, thứ tự tác giả cần 41 lượt mở, churn chỉ cần 31. Không suy rộng kết quả trên 11 kho chính.
- Thử ưu tiên cả rule trong file làm giảm trung bình từ 26,00 xuống 15,89 vị trí khi dùng tác giả. Lịch sử kho đạt 15,84. Khi chưa có lint, thứ tự quy tắc có ích trong mô phỏng, phần lợi ích riêng theo người vẫn chưa rõ.
- Trên 360 PR âm, mô phỏng không được dừng sớm nhờ biết nhãn. Phải duyệt đủ 799 lượt file ứng viên và 8.483 vị trí cho mọi cách sắp xếp không dùng lint. Các trường hợp không có vị trí ứng viên được tính 0.

[Nhật ký từng lượt](walk.csv) · [Tổng hợp từng kho](groups.csv). Trong paired.csv, số dương ở cột average biểu thị phương pháp đầu cần ít bước hơn phương pháp đối chứng, hoặc trúng nhiều hơn trong 5 vị trí đầu với chỉ tiêu hit5.

## 3. Khi reviewer đã có ESLint

Đã chạy lại ESLint 9.39.5 cho HEAD trên các dòng thêm, dùng cấu hình ba rule cố định và chưa lọc mức tăng so với BASE. Chỉ tính trúng khi trùng file, rule và dòng của V1. Đơn vị là cảnh báo, khác với vị trí cú pháp chưa lọc.

- Trên 269 PR dương, theo đường dẫn và dòng cần 293 lượt xem cảnh báo để gặp vị trí V1 đầu tiên. Xếp file và rule theo hồ sơ tác giả cần 318 lượt, lịch sử kho 317 lượt. Chưa có lý do để xếp lại cảnh báo bằng C4.
- Trên 360 PR âm, 50 PR vẫn có cảnh báo trên dòng thêm, tổng cộng 121 lượt. Cảnh báo có thể hợp lệ theo ESLint nhưng không thỏa điều kiện tăng số vi phạm trong cùng file của V1. Không gọi đây là 121 lỗi nhận diện sai.
- Khi đã chạy chính phép đối chiếu V1 trên BASE và HEAD, hệ thống có thể chỉ thẳng vị trí. Không sử dụng lại mức khớp của thuật toán đó với chính nó như bằng chứng C4 hữu ích.

[Đối chiếu theo dòng](lint.csv) · [Tổng hợp](history-summary.csv). Bộ dữ liệu đã được sàng lọc theo sự đồng thuận giữa các bộ phân tích, không dùng kết quả làm ước lượng độ chính xác tổng quát của ESLint.

## 4. Phạm vi có thể trình bày trước hội đồng

> DevCARE-SE có thể hiển thị vi phạm hiện tại cùng dẫn chứng gần nhất của cùng quy tắc trong lịch sử PR của người mở. Trên 269 PR có mức tăng vi phạm, 250 PR có ít nhất một dẫn chứng phù hợp. Mô phỏng kiểm chứng được khả năng truy xuất và số hồ sơ phải tra theo quy trình giả định. Chưa đo thời gian thực, mức độ hiểu code hay chất lượng phản hồi của reviewer.

Tách hai chức năng khi bàn giao. Giữ nguyên 4C để ưu tiên PR trong bản nghiên cứu. Khi đã có cảnh báo được đối chiếu, ưu tiên hiển thị vị trí rồi cho mở lịch sử liên quan. Có thể triển khai tra cứu lịch sử độc lập với trọng số 0,26. Thí nghiệm này không xác nhận trọng số đó.

Để kiểm chứng tác động lên người thật sau này, giữ cùng PR, cùng thứ tự 4C và cùng cảnh báo. Phân ngẫu nhiên phiên bản có hoặc không có liên kết lịch sử cho các reviewer khác nhau, cân bằng theo PR và reviewer. Yêu cầu tìm dẫn chứng đúng hoặc kết luận chưa có trong phạm vi dữ liệu. Ghi thời gian, số lần mở và độ chính xác câu trả lời. Không cho một người xem lại cùng PR. [Parnin và Orso, ISSTA 2011](https://faculty.cc.gatech.edu/~orso/papers/parnin.orso.ISSTA11.pdf) chỉ ra hạn chế khi suy hành vi lập trình viên từ danh sách vị trí xếp hạng trong nghiên cứu định vị lỗi. Đây là lý do giữ giới hạn diễn giải, không phải bằng chứng về DevCARE.

## Tái lập

[Kế hoạch](PROTOCOL.md) · [Đặc tả nhãn tự động V1](../c4-reference-20261215/PROTOCOL.md) · [Điều kiện chọn PR](../c4-students-20261215/KET-LUAN.md). Tập chính gồm PR đã merge, một commit và có lịch sử. Các lát cắt top10 và time là tập con, không cộng lại. Hai kho phụ thiếu xác minh trực tiếp về môn học. Lịch sử giới hạn theo mẫu và được dựng hồi cứu. Việc có nhãn trước đây khi review thực tế chưa được xác nhận. Các khoảng mô tả dùng 20.000 lần lấy lại kho theo cặp, seed 20261215. Không tính khoảng cho hai kho bổ sung.

Từ bản sao trong cùng cấu trúc thư mục, chạy lần lượt python -B prepare.py, python -B study.py, python -B validate.py, python -B cards.py và node test.cjs. Cần Python 3.12, NumPy, Git, Node, các thư viện có sẵn của BE và FE. [Đọc blob](prepare.py) và [lint](lint.cjs) không thực thi mã sinh viên. [Mô phỏng](study.py) dùng thứ tự giữ nguyên và chỉ đọc nhãn khi kiểm tra trúng. [Kiểm tra](validate.py) đối chiếu lịch sử với bản ghi sàng lọc. [Kiểm thử DOM](test.cjs) duyệt đủ 629 phiếu và xác minh số liên kết. Phiếu chứa đường dẫn truy ngược được tới dự án, chỉ dùng nội bộ. Không sửa core, BE hoặc FE.
