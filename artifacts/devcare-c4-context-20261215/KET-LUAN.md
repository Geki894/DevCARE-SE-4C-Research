# DevCARE-SE · C4 có làm thay đổi quyết định review?

**Kết luận ngày 15/12/2026.** Đề xuất dùng C4 = L/(1+L) cho lần kiểm chứng tiếp theo. Mức bão hòa đã giảm rõ trên các mẫu đang có. Dữ liệu cho thấy cùng một PR có thể đổi thứ tự khi thay lịch sử kho bằng lịch sử tác giả. Lợi ích về thứ tự xếp hạng trên tập chính nhỏ và chưa lặp lại nhất quán. Không dùng làm căn cứ đánh giá năng lực sinh viên.

[Mở phiếu so sánh 629 PR](C4.html) · [Từng thành phần và hạng](decision.csv) · [Lịch sử theo rule](history.csv) · [Tổng hợp](summary.csv) · [So sánh theo cặp](ratio-deltas.csv)

## 1. Giữ nguyên phép cộng và thay riêng C4

S = 0,32 C1 + 0,24 C2 + 0,18 C3 + 0,26 C4. C1–C3 lần lượt đo dòng thay đổi, điểm rẽ nhánh trên dòng thêm và vị trí có thể kiểm tra ba quy ước. Giữ cách tính của [vòng nghiên cứu 4C](../devcare-four-20261215/KET-LUAN.md), kể cả quy ước đầu vào 0 đóng góp 0. Đã kiểm tra từng giá trị C1–C3 và tái lập điểm cũ trên tất cả 629 PR và lát cắt thời gian. Không thay đổi core, BE hoặc FE sản phẩm.

Với mỗi rule r thuộc curly, no-nested-ternary, object-shorthand, gọi m là số vị trí có thể kiểm tra trong PR hiện tại. Trên PR cùng tài khoản và kho đã merge trước khi mở PR này, n là tổng số vị trí tương ứng, k là số vị trí thuộc [bằng chứng V1](../c4-reference-20261215/PROTOCOL.md) dương ở cùng file và rule. Đếm vị trí, không đếm số PR. Không đọc nhãn hiện tại để tính điểm.

1. Giữ nguyên tần suất làm trơn q = (k + 1)/(n + 2). Khi n bằng 0, q khởi tạo bằng 0,5. Cần hiển thị trạng thái chưa có quan sát. Bộ chính đã sàng lọc để mỗi người có ít nhất một PR trước đó, nên chưa kiểm chứng khi tác giả hoàn toàn mới.
2. Tính L = tổng của m × q trên ba rule. L bằng tổng các điểm gợi ý file ở vòng trước. Đây là tổng có trọng số, có thể lớn hơn 1 và dùng cả số lượng cấu trúc lẫn lịch sử.
3. Đổi từ C4 cũ = 1 − tích các (1 − q) mũ m sang **C4 = L/(1 + L)**. L bằng 0, 1, 3, 9 lần lượt cho 0, 0,5, 0,75, 0,9. Số 1 chọn một đơn vị L làm mốc giữa. Đây là quyết định thiết kế, không phải ngưỡng chuẩn của ngành. Với mọi L hữu hạn không âm, hàm tăng và nhỏ hơn 1. C4 vẫn tiệm cận 1, vượt 0,99 khi L > 99. Khi L rất lớn có thể tiếp tục bão hòa do làm tròn. Không diễn giải điểm như xác suất.
4. Giữ nguyên đánh giá theo vị trí và cách chọn file. Đổi phép chuẩn hóa C4 của PR không làm thay đổi thứ tự file trong PR.

### Kết quả về bão hòa

| Công thức trên 629 PR | C4 > 0,99 | C4 > 0,95 | Làm tròn 6 chữ số thành 1 | Giá trị khác nhau | AP |
|---|---:|---:|---:|---:|---:|
| Tích cũ | 167 | 203 | 51 | 486 | 0,9025 |
| Phân vị của L | 6 | 37 | 1 | 449 | 0,9058 |
| L/(1+L) | 0 | 21 | 0 | 550 | 0,9072 |

[Kế hoạch ban đầu](PROTOCOL.md) đặt phân vị làm cách chính. Phân vị dùng [hàm phân phối giữa của Ma, Genton và Parzen](https://www.ism.ac.jp/editsec/aism/pdf/10463_2008_Article_215.pdf#page=3). So với phân vị dùng lịch sử kho, chênh AP của cách chính là +0,00352, khoảng 95% [−0,00020, +0,00807]. Xem [phép so sánh đã đặt trước](paired.csv), dòng repo, author, pool, AP.

Phép chia L/(1+L) đã được đưa vào kế hoạch như kiểm tra độ nhạy. Đề xuất chuyển sang công thức này sau khi xem kết quả do dễ giải thích mốc giữa, không cần phân phối tham chiếu riêng cho C4 và giữ 550 giá trị phân biệt. Trong đó 80 PR không có vị trí nên cùng bằng 0. Kết quả của công thức được chọn sau khi xem dữ liệu là thăm dò. Các khoảng không hiệu chỉnh việc thử nhiều công thức.

## 2. Biết đúng tác giả có giúp ích?

Ba lần tính trên cùng PR giữ nguyên trọng số và C1–C3. Một lần dùng lịch sử tác giả, một lần dùng lịch sử toàn kho gồm cả tác giả và một lần thay bằng người khác đã có lịch sử cùng kho. Việc bỏ hẳn C4 chỉ là đối chứng phụ vì đồng thời mất cả thông tin cấu trúc mà C4 sử dụng.

| Mẫu | Số PR | AP tác giả | AP cả kho | AP thay người | PR dương trong 10% đầu, tác giả và kho |
|---|---:|---:|---:|---:|---:|
| Giữ lần lượt từng kho | 629 | 0,9072 | 0,9022 | 0,8960 | 63/69 và 60/69 |
| Sau mốc thời gian chung | 189 | 0,8569 | 0,8610 | 0,8693 | 19/23 và 19/23 |
| Hai kho bổ sung | 105 | 0,5740 | 0,5770 | 0,5857 | 5/12 và 5/12 |

- **Tập chính.** Mức tăng AP so với lịch sử kho là 0,00493, khoảng bootstrap theo kho 95% [0,00043, 0,01075]. So với thay người là 0,01119 [0,00332, 0,02091]. Khi dùng ngân sách 10%, Precision = 63/69 = 91,3% và Recall = 63/269 = 23,4%. C4 cũ cũng đạt 63/69. Với 20%, công thức mới và lịch sử kho cùng đạt 114/132, tích cũ đạt 112/132. Đây là hiệu quả xếp hạng hồi cứu trên mẫu, chưa có số đo accuracy của toàn sản phẩm.
- **Tập trung vào một kho.** Chỉ F09 tăng số dương ở ngân sách 10% so với lịch sử kho, từ 6 lên 9 trong 11 lượt. [Bỏ F09 khỏi thống kê](omit.csv), hai cách cùng đạt 54/58. AP trung bình vẫn tăng 0,00258. Phép bỏ kho này giữ nguyên điểm đã tính. [Các kho riêng](by-repo.csv) · [Đối chứng thay người](swapped-groups.csv).
- **Thời gian.** Dùng 439 PR đã merge trước ngày 01/07/2026 lúc 06:30:02 UTC để chuẩn hóa C1–C3, loại một PR đang mở, đánh giá 189 PR mở từ mốc này. Cập nhật lịch sử theo từng thời điểm mở. Chênh AP tác giả so với kho −0,00403 [−0,02778, +0,01555]. Có 7 kho, 6 kho đủ hai lớp. Kiểm tra bổ sung theo 30% PR cuối của từng kho, dùng mốc riêng và chỉ lấy các PR đã merge trước từng mốc để chuẩn hóa. Trên [194 PR](forward-summary.csv), tác giả đạt 21/24, kho 20/24, AP lần lượt 0,9191 và 0,9138. Hai lát cắt thời gian là các tập con chồng lấn của mẫu chính, không cộng cỡ mẫu.
- **Hai kho bổ sung.** F10 và F31 chưa tham gia thử nghiệm xếp hạng chính. Từ Git dựng thêm 105 PR đích và 7 PR lịch sử, không trùng HEAD hay tài khoản với tập gốc. Đối chiếu theo rule, đường dẫn, dòng với các phép sàng lọc ESLint và Babel. Chỉ có 25 PR dương. [Nguồn gốc môn học gián tiếp](../c4-students-20261215/KET-LUAN.md) nên chỉ báo mô tả. Dùng 629 PR làm tham chiếu ngoài kho cho C1–C3, không coi đó là quá khứ của hai kho. Cả hai công thức tác giả và kho đạt 5/12, thấp hơn 6/12 của tích cũ. Mẫu này chưa ủng hộ kết luận tổng quát.

### Trường hợp minh họa khác biệt

[Mở F09 · PR 190](C4.html), mã 7dd5e22beac6cc3. Đây là ví dụ chọn sau khi đã biết kết quả. C1–C3 đóng góp tổng cộng 0,557831 trước cộng C4.

| Rule | m hiện tại | k/n của tác giả | q của tác giả |
|---|---:|---:|---:|
| curly | 8 | 31/198 | 0,160000 |
| no-nested-ternary | 11 | 0/139 | 0,007092 |
| object-shorthand | 28 | 25/1607 | 0,016159 |

L = 8 × 32/200 + 11 × 1/141 + 28 × 26/1609 ≈ 1,810469. C4 ≈ 0,644188. Tổng 4C = 0,725320. Dùng cả kho cho 0,710899. PR từ hạng 12 lên hạng 9 trong 108 PR, vào danh sách 11 PR. [Bằng chứng sau khi chấm](../c4-reference-20261215/anchors.csv) nằm ở EditDraftService.js dòng 84 và 94 và ViewPendingRewardService.js dòng 14. PR này cũng nằm trong danh sách của công thức tích cũ.

## 3. Kiểm tra khác và giới hạn

- [5.000 lần thay hồ sơ](swap-summary.csv) dùng người khác chọn đều trong các tác giả có PR đã merge trước mốc mở. Mỗi lượt thay độc lập từng PR, không đổi diff, nhãn, C1–C3 hoặc lịch sử đã quan sát. 514/629 PR có cả vị trí và tác giả thay thế. Các trường hợp không thể thay giữ nguyên điểm. Đây là đối chứng mô phỏng, không phải thử nghiệm ngẫu nhiên trên người hay kiểm định hoán vị. Độ dài lịch sử có thể khác. Khoảng cho đối chứng này lấy mẫu lại kho sau khi tính trung bình mô phỏng.
- [Kiểm tra theo vị trí và file](context.csv). Với 549 PR có vị trí, sai số Brier trung bình theo PR của tần suất q cá nhân là 0,04552 so với 0,04255 của kho, thấp hơn là tốt hơn. Brier áp dụng cho dự báo nhãn ở từng vị trí theo [định nghĩa sai số bình phương](https://www.ecmwf.int/sites/default/files/elibrary/2007/15489-verification-probability-forecasts.pdf#page=17), không áp dụng cho tổng 4C. Thêm dữ liệu tương đương một PR điển hình của kho vào tần suất tác giả cho 0,04230, chênh lệch với kho còn chưa rõ. Trên 212 PR dương có từ hai file ứng viên, chọn đúng file dương đầu tiên 169 lần so với 168 lần khi dùng kho. Không có cơ sở hứa hẹn tiết kiệm thời gian review.
- Tổng hợp AP bằng trung bình precision tại mức điểm của từng PR dương, đồng hạng dùng chung ngưỡng, sau đó trung bình đều các kho có đủ hai lớp. Ngân sách làm tròn lên theo kho, hòa điểm ưu tiên mở trước rồi PR nhỏ hơn. Khoảng phân vị lấy mẫu lại kho theo cặp 20.000 lần, seed 20261215. Các script sử dụng thứ tự rút mẫu khác nhau nên cận có thể lệch nhẹ. Khoảng mô tả giữ điểm cố định, không huấn luyện lại hay hiệu chỉnh chọn phương pháp.
- Mẫu đã merge một commit. Nhãn cú pháp V1 [đối chiếu tự động](../c4-audit-113-20261215/KET-LUAN.md) chưa được hai người xác nhận. Chỉ dùng nhãn trước đây để mô phỏng lịch sử, không chắc lúc mở PR đã có nhãn. [Chỉ 24 PR chính có thời gian mở giao nhau](../c4-experiment-20261215/checks.json). Kết quả không xác lập quan hệ nhân quả, độ chính xác dự báo bug, hoặc tác động lên sinh viên.

## 4. Điều kiện để khẳng định lợi ích cá nhân hóa

Khóa công thức và trọng số trước khi thu nhóm mới. Chấm song song cùng PR với lịch sử tác giả và lịch sử kho tại lúc mở, lưu thời điểm có nhãn. Nếu muốn đo tác dụng với người review, phân ngẫu nhiên bản gợi ý theo tác giả hoặc theo kho cho các reviewer khác nhau trên cùng PR, cân bằng theo reviewer, che nguồn gợi ý và không để một người đọc cùng PR hai lần. Đo file dương đầu tiên, thời gian đến phát hiện được xác nhận và báo sai ở PR âm. Báo kết quả theo nhóm kể cả trường hợp không tìm được lỗi. Cần dữ liệu thu mới để xác nhận lợi ích riêng. Trước đó chỉ nên trình bày tính minh bạch và kết quả thăm dò.

## Kiểm tra lại

Chạy trong bản sao có các thư mục đầu vào cạnh nhau bằng Python 3.12, NumPy, Git, Node, TypeScript của BE và jsdom của FE. Thứ tự chạy là python -B extra.py, prepare.py, study.py, swap.py, sensitivity.py, cards.py (mỗi tệp dùng python -B), rồi node test.cjs. [Dữ liệu thêm](extra-meta.csv) · [Đầu vào](inputs.csv) · [Mã thu thập](extra.py) · [Kiểm tra lịch sử](prepare.py) · [Thử công thức](study.py) · [Thay hồ sơ](swap.py) · [Cắt theo thời gian](sensitivity.py). Trong summary.csv, ratio là công thức đề xuất, ratio_pool là đối chứng kho, author là phân vị, old là tích và no4 là bỏ C4. Trong scores.csv, term4 và rank dùng phương án phân vị. Hãy dùng decision.csv cho đóng góp và hạng của L/(1+L). Phiếu HTML và tệp chi tiết chỉ dùng nội bộ do có thể liên kết lại với dự án sinh viên.
