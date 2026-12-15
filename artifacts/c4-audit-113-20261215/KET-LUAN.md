# DevCARE-SE · Kiểm toán kỹ thuật 113 PR

Ngày 15/12/2026. **Có thể chốt nhãn tự động V1 cho nghiên cứu hồi cứu về sự gia tăng vi phạm quy ước. Chưa có kiểm định độc lập của hai người và không có căn cứ để gọi đây là độ chính xác phát hiện mọi vi phạm mới.**

## Câu hỏi có thể bảo vệ

Với cùng một file và một trong ba quy tắc, số vị trí vi phạm ở HEAD có lớn hơn BASE và có ít nhất một vị trí bắt đầu trên dòng thêm không? Một cặp file và rule thỏa điều kiện là đủ để PR có nhãn 1. Nhãn 0 có nghĩa không thỏa điều kiện này. Quy tắc áp dụng gồm curly (all), no-nested-ternary và object-shorthand (properties). Phạm vi gốc nằm trong [đặc tả V1](PROTOCOL.md).

Việc xác định một đại lượng cú pháp bằng chương trình riêng phù hợp với cách dùng oracle theo đặc tả được mô tả trong [Barr và cộng sự, IEEE TSE](https://coinse.github.io/publications/pdfs/Barr2015qd.pdf). [ACM SIGSOFT Empirical Standards, mục Repository Mining](https://www2.sigsoft.org/EmpiricalStandards/docs/standards) yêu cầu giải thích cách đo và độ phù hợp của phép đo. Phần hướng dẫn về nhiều người gán nhãn và độ tin cậy giữa họ áp dụng khi có gán nhãn thủ công. Đây là căn cứ cho phương pháp và giới hạn công bố, không phải bảo đảm hội đồng chấp nhận bộ quy ước cụ thể.

## Kết quả đối chiếu

| Phạm vi | PR | Lượt file | Nhãn 1 | Nhãn 0 | Khớp cả ba quyết định theo rule với V1 |
|---|---:|---:|---:|---:|---:|
| Trường hợp cần xem ngữ cảnh | 58 | 590 | 34 | 24 | 58 |
| Chọn ngẫu nhiên từ phần còn lại | 55 | 250 | 25 | 30 | 55 |
| Mẫu kiểm toán | 113 | 840 | 59 | 54 | 113 |
| Toàn bộ, bao gồm mẫu kiểm toán | 701 | 4.023 | 311 | 390 | 701 |

[Nhật ký 113 PR](review-log.csv) · [Đối chiếu toàn bộ](all701.csv) · [Kết quả phân tầng](results.json) · [Bằng chứng file và dòng](evidence.csv).

Trong mẫu 113 có 99 PR đánh giá và 14 PR bổ sung lịch sử. Tập 701 gồm 629 PR đích và 72 PR chỉ phục vụ lịch sử. Các kết quả kỹ thuật không thay đổi nhãn đã dùng để mô phỏng C4-D. Không có thêm nhãn được xác nhận tại thời điểm review cũ.

1. Dùng mã hồ sơ cùng SHA từ danh mục đầu vào. Kiểm tra HEAD chỉ có một parent là BASE. Đọc lại đối tượng Git, tự lập danh mục file và băm kiểm tra nội dung. Phân tích bằng SWC WebAssembly 1.11.24 qua chương trình riêng. Không dùng điểm C4, đầu ra DevCARE hoặc nhãn V1 để ra quyết định. Không chạy mã của sinh viên.
2. [Khóa kết quả](sealed.json) trước khi đối chiếu với nhãn và công cụ cũ. Mọi file đều được phân tích. Không thấy khác biệt về số lượng trước, sau và số vị trí trên dòng thêm theo từng rule. Khi dùng [Histogram thay cho Myers](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt---diff-algorithmpatienceminimalhistogrammyers), hai PR thay đổi tập vị trí trên dòng thêm nhưng không đổi quyết định PR hoặc rule.
3. Thử biến đổi có kiểm soát trên một bản sao trong bộ nhớ của một file HEAD mỗi PR trong mẫu. Với mỗi rule, chèn một ví dụ vi phạm, sau đó một biến thể đã sửa. [339 cặp thử](controls.csv) cho đúng chênh lệch dự kiến bằng SWC, TypeScript và Oxc. Đây là phép kiểm khả năng đếm trên mã đã biến đổi, không phải 339 PR thật hoặc bằng chứng độ chính xác ngoài mẫu.

## Kiểm tra giới hạn của nhãn 0

[Đối chiếu mã cụ thể](counterexamples.csv) cho thấy ít nhất bốn PR nhãn 0 có vị trí vi phạm xuất hiện ở đoạn mã mới hoặc được thay đổi. Đây là các ví dụ đã đọc và đối chiếu, không phải ước lượng tỷ lệ bỏ sót.

- [SHMS_Hackathon #141](https://github.com/le-mq/SHMS_Hackathon/pull/141) có [khối if ở BASE](https://github.com/le-mq/SHMS_Hackathon/blob/3fc4a9f7d8535037e203f7e483ce71502e573771/FE/src/components/HackathonConfig.jsx#L145-L148) bị chuyển thành [if thiếu ngoặc ở HEAD](https://github.com/le-mq/SHMS_Hackathon/blob/c299eff54098b1e7d531ef84df6f34efb0aef5c4/FE/src/components/HackathonConfig.jsx#L125). Số vi phạm curly trong file giảm từ 6 xuống 4.
- Ba ví dụ khác gồm thêm một nhánh thiếu khối lệnh ở hàm mới khi xóa hàm cũ, thêm nhánh trong hàm định dạng giá trị giải thưởng và đổi vị trí biểu thức ba ngôi lồng nhau sang mã hiển thị trạng thái nộp bài.

Nếu chỉ yêu cầu vị trí trên dòng thêm và bỏ điều kiện tăng số lượng, [28 PR trong mẫu và 51 PR trên toàn tập](sensitivity.json) chuyển từ 0 sang 1. Các trường hợp đó có thể gồm cả mã cũ được di chuyển hoặc đổi nội dung. Không tự đổi nhãn và không coi tất cả là lỗi bỏ sót.

## Quyết định nghiên cứu

- Giữ V1 với tên **nhãn tự động về gia tăng vi phạm quy ước theo file**. Có thể dùng V1 để so sánh hồi cứu bốn biến thể C4 trên cùng tập. Không đổi C3, công thức, trọng số hay core. Chưa kết luận công thức nào tốt hơn.
- Không công bố 113/113 là accuracy, không ghi hai người chấm, không tính Cohen’s κ như sự đồng thuận giữa người chấm. Cùng một trợ lý triển khai các lượt kiểm tra, đã biết số liệu và một số ví dụ trước. Các chương trình chia sẻ đặc tả, Git và dữ liệu đã được chọn qua sàng lọc đồng thuận. Độc lập ở đây giới hạn ở công cụ, mã thực thi và đầu vào không chứa điểm dự báo. Không dùng kết quả tự động để nhận mức tin cậy của kế hoạch kiểm toán bằng người.
- Nếu mục tiêu là mọi vi phạm mới ở cấp vị trí hoặc giá trị thực tế đối với người review, cần bộ nhãn theo ngữ cảnh khác. Các phiếu mù gốc được giữ nguyên. Theo [hướng dẫn nghiên cứu về LLM trong kỹ thuật phần mềm](https://llm-guidelines.org/guidelines/human-validation/), không nên đồng nhất phán đoán của AI với đánh giá con người.
- Khi trình bày, phân biệt độ tái lập của phép đo với độ hiệu quả xếp hạng. Với kiểm định C4 phải giữ cố định policy và ba thành phần còn lại, tách nhóm kiểm định và báo cáo độ bất định. Nếu đánh giá khả năng phát hiện vi phạm của chính DevCARE thì cần đối chứng khác vì bộ dữ liệu đã qua sàng lọc.

## Tái kiểm

Thư mục nghiên cứu song song với c4-students-20261215 và c4-reference-20261215. Để dựng lại từ mã nguồn cần hai thư mục đầu vào này gồm Git bare, thư viện và tệp phiên bản trước. Chạy trong bản sao mới với npm ci --ignore-scripts rồi chạy lần lượt probe.py, compare.py, challenges.py và cases.py bằng Python 3.12. Muốn đọc kết quả không cần chạy mã. Trong audit113.csv và all701.csv ba bit lần lượt là curly, no-nested-ternary và object-shorthand. Máy tính bảng có thể tự xóa số 0 đầu, nên dùng review-log.csv với các cột riêng. Các tệp chứa định danh liên kết được tới PR công khai, nên chỉ đưa số tổng hợp lên slide.
