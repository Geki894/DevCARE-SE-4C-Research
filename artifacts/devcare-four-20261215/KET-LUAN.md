# DevCARE-SE · Thực nghiệm giữ phép cộng 4C

Ngày 15/12/2026 · [Phiếu 629 PR](review-4C.html) · [Điểm và đóng góp từng C](scores.csv) · [So sánh](comparison.csv) · [Chênh lệch và khoảng 95%](uncertainty.csv)

**Có thể giữ phép cộng 4C và trọng số hiện tại trong bản thử nghiệm.** C2 mới có bằng chứng cải thiện thứ tự so với cách đo trên toàn hàm. C3 cho biết chính xác có bao nhiêu vị trí cần đọc. C4 kết hợp lịch sử với cấu trúc PR có tín hiệu bổ sung so với 3C. So với dùng lịch sử cả kho, phần lợi ích riêng của danh tính tác giả chưa rõ. Chưa đủ bằng chứng để dùng điểm đánh giá năng lực sinh viên.

## 1. Phép tính đề xuất để trình diễn

Giữ [trọng số BE](../../DevCare-BE/config/risk-policy.json#L47). Đây là ràng buộc thiết kế của lần thử. [Bài báo gốc](D:/Year2026/Summer2026/Paper/crawlDataset/DevCarePaper/main.tex#L118) lấy trung bình phân bổ của năm chuyên gia cho định nghĩa cũ. Chưa kiểm chứng lại trọng số cho các đại lượng mới.

**S = 0,32 × C1 + 0,24 × C2 + 0,18 × C3 + 0,26 × C4.** Điểm cao được ưu tiên trước. Không áp các ngưỡng cảnh báo cũ, không quy đổi ra phần trăm có lỗi.

| Thành phần | Đầu vào quan sát được | Diễn giải |
|---|---|---|
| C1 | Tổng dòng thêm và xóa trên các file JS/TS còn ở HEAD trong phạm vi V1 | Quy mô thay đổi |
| C2 | Số điểm rẽ nhánh có vị trí bắt đầu trên dòng thêm, kể cả ngoài hàm | Lượng logic điều khiển phải đọc trong phần thay đổi |
| C3 | Số thân điều khiển, biểu thức ba ngôi và thuộc tính object thuộc diện xem xét trên dòng thêm | Số vị trí có thể kiểm tra ba quy ước, gồm cả vị trí tuân thủ |
| C4 | Số vị trí của từng loại trong PR kết hợp tần suất vi phạm cùng loại trước đây của tác giả | Ưu tiên kiểm tra những loại cấu trúc từng có vi phạm, kèm số quan sát lịch sử |

**Quy tắc tính C1–C3.** Với x dương, lấy (số PR thấp hơn + ½ số PR bằng x) / N. Dùng phân phối tham chiếu chung của 10 kho còn lại cho từng lần giữ riêng một kho. Khi x = 0 quy ước đóng góp 0. Phân vị giữa dựa trên [Ma, Genton và Parzen](https://www.ism.ac.jp/editsec/aism/pdf/10463_2008_Article_215.pdf#page=3). Quy ước số 0 và việc chọn tập tham chiếu do nhóm nghiên cứu đặt ra. Việc đổi C1 thô sang phân vị cho phép cộng cùng thang với các C khác.

**C2 và C3 tính từ [bộ đếm cú pháp](sites.cjs).** C2 đếm if, vòng lặp, catch, switch, case, conditional expression và toán tử &&, || tại vị trí của toán tử. Đây là số đếm trên dòng thêm, không đo chênh lệch độ phức tạp và không kết luận nhánh chưa từng có trong BASE. C3 đếm thân if/else hoặc vòng lặp kể cả có block, conditional expression kể cả không lồng, property assignment và shorthand kể cả hợp lệ. Một dòng có thể có nhiều vị trí. C3 mới thay đổi nội hàm từ phát hiện SonarQube sang phạm vi kiểm tra cú pháp. Nếu bắt buộc giữ nghĩa SonarQube thì thí nghiệm này chưa kiểm chứng được C3 sản phẩm.

**C4 theo từng loại vị trí.** Với rule r, m là số vị trí trong PR hiện tại. Từ những PR cùng tài khoản và kho đã merge trước thời điểm mở, n là tổng số vị trí có thể kiểm tra, k là số vị trí khớp bằng chứng V1 dương của rule trong file đủ điều kiện. Một PR cũ có thể đóng góp nhiều vị trí. Các rule là curly, no-nested-ternary và object-shorthand. Chỉ xét lịch sử trong bộ dữ liệu đã chọn.

- Tần suất làm trơn q = (k + 1)/(n + 2). Đây là quy tắc Laplace với prior Beta(1,1), xem [Gelman và cộng sự, Bayesian Data Analysis, chương 2](https://sites.stat.columbia.edu/gelman/book/BDA3.pdf#page=42). Khi n = 0, q khởi tạo bằng 0,5. Có 15 PR có ít nhất một loại đang xuất hiện mà chưa có lịch sử loại đó. Đây là giả định dễ ảnh hưởng kết quả khi ít dữ liệu.
- C4 = 1 − ∏ᵣ (1 − qᵣ)ᵐʳ với số mũ là số vị trí m của từng rule. Nếu không có vị trí nào, tích bằng 1 và C4 bằng 0. Đây là công thức thử nghiệm của nhóm. Dạng tích sẽ có diễn giải xác suất trong mô hình các phép thử độc lập xác suất cố định. Các vị trí trong cùng file và PR có thể liên quan nhau, tần suất được ước lượng và nhãn V1 còn đòi mức tăng trong file. Chỉ dùng như chỉ số ưu tiên.
- Điểm gợi ý file = tổng m của từng loại trong file nhân q của loại đó rồi cộng lại. Xếp giảm dần. Điểm file không cộng lần nữa vào S. [Tần suất từng rule](site-rates.csv) · [Lịch sử dùng cho từng PR](../c4-reference-20261215/links.csv) · [Vị trí dòng và cột](locations.json).
- [Jiang, Tan và Kim](https://people.csail.mit.edu/hunkim/papers/jiang-ase2013.pdf) nghiên cứu cá nhân hóa dự đoán defect. [Kamei và cộng sự](https://das.encs.concordia.ca/pdf/Kamei_TSE2013.pdf) nghiên cứu rủi ro ở cấp thay đổi với các đặc trưng quy mô và kinh nghiệm. Hai nguồn là cơ sở để đặt giả thuyết. Chúng không kiểm chứng C4 này hoặc ba quy ước trên sinh viên.

## 2. Ví dụ đối chiếu F04 · PR 32

Mã 5ae60ce20dd3c67, cùng ví dụ của lần thử trước. [Xem phiếu](review-4C.html). Có 201 dòng thay đổi, 24 điểm rẽ nhánh, 17 vị trí cần xem. Phân vị từ 613 PR của kho khác cho C1 = 0,587276, C2 = 0,670473, C3 = 0,434747.

| Rule | Số vị trí hiện tại | k/n trước đó | q sau làm trơn |
|---|---:|---:|---:|
| curly | 3 | 18/22 | 19/24 |
| no-nested-ternary | 14 | 10/40 | 11/42 |
| object-shorthand | 0 | 0/27 | 1/29 |

C4 = 1 − (1 − 19/24)³ × (1 − 11/42)¹⁴ = 0,999871. Tổng điểm 0,187928 + 0,160914 + 0,078254 + 0,259967 ≈ **0,687063**, hạng 8/16. File được gợi ý là MemberOfferSection.jsx. Sau khi tính điểm, đối chiếu [bằng chứng](../c4-reference-20261215/anchors.csv) cho thấy no-nested-ternary tăng từ 0 lên 1 tại dòng 73. Lịch sử cả kho cũng chọn đúng file này. Ví dụ chỉ minh họa phép tính.

## 3. Bằng chứng thực nghiệm

629 PR một commit đã merge từ 11 kho, 269 dương, thêm 72 PR chỉ dùng làm lịch sử. [V1](../c4-reference-20261215/PROTOCOL.md) yêu cầu cùng file và rule có số vi phạm HEAD lớn hơn BASE và có vị trí bắt đầu trên dòng thêm. Đây là nhãn máy [đã đối chiếu kỹ thuật](../c4-audit-113-20261215/KET-LUAN.md). Không có hai người chấm độc lập. Bản thử chỉ xử lý coding convention.

Xếp trong từng kho, lấy 10% hoặc 20% làm tròn lên. Điểm làm tròn 6 số lẻ. Phá hòa bằng thời gian mở rồi số PR. Precision = số dương tìm được / số PR lấy. Recall = số dương tìm được / tổng dương. AP là tổng precision nhân mức tăng recall tại từng ngưỡng, lấy trung bình đều các kho có hai lớp. Khi bỏ một C thì các trọng số còn lại giữ nguyên.

| Phương án | AP | 10% | 20% |
|---|---:|---:|---:|
| Chỉ số dòng thô | 0,8517 | 59/69 | 106/132 |
| 4C dùng C2 trên toàn hàm | 0,8942 | 63/69 | 113/132 |
| 4C bỏ C3 | 0,9010 | 63/69 | 110/132 |
| 3C bỏ C4 | 0,8932 | 62/69 | 114/132 |
| 4C dùng lịch sử cả kho | 0,8984 | 61/69 | 113/132 |
| 4C dùng lịch sử tác giả theo vị trí | 0,9025 | 63/69 | 112/132 |

**C2** thay toàn hàm bằng điểm rẽ nhánh trên dòng thêm giúp tăng AP 0,0083, khoảng 95% [0,0030, 0,0143]. Cách đo toàn hàm là đối chứng của [lần nghiên cứu trước](../devcare-evidence-20261215/KET-LUAN.md), khác C2 cognitive delta của BE.

**C3** thêm vào cùng C1, C2, C4 tăng AP 0,0015, khoảng [−0,0007, 0,0039]. Có lợi cho truy vết vị trí. Chưa có bằng chứng chắc chắn về xếp hạng. C3 đếm vùng cú pháp cần thiết cho V1, không tính quyết định vi phạm hoặc số tăng hiện tại. C2 và C3 trùng một phần cấu trúc. C4 cũng dùng số vị trí, nên có thể đếm lặp ảnh hưởng của quy mô. C3 thiếu dữ liệu phải báo thiếu khi vận hành, không thay bằng 0.

**C4** so với bỏ C4 tăng AP 0,0093, khoảng [0,0049, 0,0142]. Bỏ riêng 80 PR không có vị trí nào vẫn tăng AP 0,0092. So với thay lịch sử tác giả bằng lịch sử cả kho thì tăng 0,0041, khoảng [−0,0009, 0,0115]. Nguồn lợi có thể là cấu trúc và lịch sử chung của loại quy tắc. Dữ liệu chưa tách được lợi ích riêng của tác giả. Với ngân sách 20%, thêm C4 mất 2 PR dương. C4 vượt 0,99 ở 167/629 PR và làm tròn thành 1 ở 51 PR. Đây là điểm yếu của dạng tích, đặc biệt với PR lớn.

**Khi giữ thời gian**, dùng phân phối của 439 PR đã merge trước 01/07/2026 06:30:02 UTC, bỏ một PR đang mở và xét 189 PR sau mốc với 90 dương. Lịch sử cập nhật theo thời điểm mở mỗi PR. Cả ba phương án 3C, 4C dùng kho và 4C dùng tác giả đạt 19/23 ở 10%, tương ứng Precision 82,6%, Recall 21,1%. AP tương ứng 0,8509, 0,8627 và 0,8580, trên 6 kho có hai lớp trong 7 kho. Mẫu này đã nằm trong tập 629.

**Reviewer nên mở file nào trước?** Có 357 PR có ít nhất hai file ứng viên. Trong 212 PR dương, file đầu có vi phạm ở 169 trường hợp khi dùng lịch sử tác giả, 168 khi dùng lịch sử kho và 142 khi dùng churn lớn nhất trong các file ứng viên. So với churn, chênh +12,74 điểm phần trăm [5,16, 23,35]. So với kho, cá nhân hóa thắng 5 và thua 4, chênh +0,47 điểm [−1,61, 3,88]. [Theo file](file-first.csv) · [Tổng hợp](file-summary.csv) · [Khoảng ước lượng](file-deltas.csv). Kết quả không đo số phút tiết kiệm, hiệu quả của reviewer thật hoặc khả năng tìm lỗi nghiệp vụ.

## 4. Giới hạn và cách kiểm tra lại

[Thử nghiệm đầu](PROTOCOL.md) lấy tỷ lệ theo PR lớn nhất trong các rule áp dụng. AP 0,8941 so với 0,8911 dùng kho. Chênh lệch 0,0030 [−0,0053, 0,0153]. Đối với 265 PR dương có nhiều rule lựa chọn, lịch sử tác giả gợi ý đúng rule đầu 229 lần, dùng kho 230 lần, ưu tiên curly theo thứ tự cố định 233 lần. [Kết quả ban đầu](summary.csv) · [Đối chiếu](paired.csv) · [Chọn rule](rule-choice.csv).

[Thử theo vị trí](FILES.md) được bổ sung sau khi đã thấy kết quả đầu. Đây là đề xuất thăm dò cho bản trình diễn. Khoảng 95% lấy phân vị qua 20.000 lần lấy mẫu lại các kho theo cặp, seed 20261215, giữ nguyên điểm từng PR. Chưa hiệu chỉnh nhiều so sánh hoặc chọn công thức. Các khoảng không phải bảo đảm cho nhóm mới. Kho tham chiếu có thể chứa PR diễn ra sau trong phép kiểm tra chéo kho. Phiên bản theo thời gian giảm hạn chế này. Lịch sử dựa trên mẫu hồi cứu, chưa xác nhận nhãn đã có sẵn khi review. [Chỉ 24 PR](../c4-experiment-20261215/checks.json) có thời gian mở trùng với PR khác trong mẫu cùng kho.

**Đề xuất kiểm chứng tiếp.** Giữ nguyên công thức trước khi thu PR của các nhóm mới. Trong hai điều kiện giao diện giống nhau, phân công ngẫu nhiên và cân bằng theo reviewer và PR để một bên thấy gợi ý theo kho, bên kia theo tác giả. Không giao cùng PR hai lần cho cùng reviewer. Ghi file mở đầu, thời gian tới vi phạm V1 được xác nhận đầu tiên, số PR không tìm thấy và cảnh báo sai. Tách các PR không có vi phạm để kiểm tra cảnh báo sai. Chỉ khẳng định lợi ích cá nhân hóa nếu so sánh này cho bằng chứng phù hợp.

**Tái lập nội bộ.** Giữ cấu trúc thư mục hiện tại. Chạy python -B extract.py, python -B study.py, python -B files.py, python -B audit.py, python -B cards.py, node test.cjs. Dùng Python 3.12 có NumPy, Git, Node, TypeScript của BE, jsdom của FE và các tập dữ liệu cạnh thư mục này. Bộ đếm chỉ đọc blob, không chạy mã sinh viên. [Kiểm tra điểm](audit.py) tính lại AP và đối chiếu điểm C4 tính theo từng file với phép tính gộp toàn PR. [Kiểm thử giao diện](test.cjs) duyệt 629 phiếu. Tệp có đường dẫn code và định danh có thể truy ngược tới nhóm, chỉ chia sẻ tổng hợp khi công khai. Chưa sửa BE hoặc FE.
