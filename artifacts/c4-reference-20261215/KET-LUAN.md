# DevCARE-SE · Nhãn tham chiếu cho 701 PR

**Ngày 15/12/2026 · V1 · Đã kiểm tra tự động, chưa có người gán nhãn độc lập.**

Có thể dùng bộ này để so sánh hồi cứu cách xếp hạng PR theo mức tuân thủ ba quy ước đã định nghĩa. Chưa đủ căn cứ để tuyên bố độ chính xác của DevCARE, tỷ lệ bug, mức độ nghiêm trọng của vi phạm hay công thức C4 nào tốt nhất.

## Nhóm đã đo điều gì?

Nhãn 1 yêu cầu tồn tại một file và một rule mà số vi phạm tại HEAD nhiều hơn BASE, đồng thời có vị trí bắt đầu của vi phạm thuộc rule ấy trên dòng thêm ở HEAD. Nhãn 0 nghĩa là không thỏa điều kiện đó trên phạm vi đã quét. Tiêu chí này nhận diện sự gia tăng theo file, không bảo đảm nhận diện từng vi phạm mới. Trung tâm của nghiên cứu là ưu tiên review theo quy ước do nhóm lựa chọn. Không suy diễn các nhóm sinh viên đã cam kết tuân thủ bộ quy ước này.

| Vai trò | Nhãn 1 | Nhãn 0 | Tổng |
|---|---:|---:|---:|
| Dùng đánh giá xếp hạng | 269 | 360 | 629 |
| Chỉ bổ sung lịch sử | 42 | 30 | 72 |
| Toàn bộ | 311 | 390 | 701 |

[Danh mục PR và nhãn](inventory.csv) · [Nhãn theo từng rule](reference.csv) · [Kiểm tra từng file](files.csv) · [Vị trí dòng thêm](anchors.csv) · [Tổng hợp](summary.json).

Có 270 PR thỏa [curly](https://eslint.org/docs/latest/rules/curly), 119 PR thỏa [no-nested-ternary](https://eslint.org/docs/latest/rules/no-nested-ternary) và 41 PR thỏa [object-shorthand](https://eslint.org/docs/latest/rules/object-shorthand) chế độ properties. Không cộng ba số này vì một PR có thể thỏa nhiều rule. Cột qualifying_file_rule ở anchors.csv cho biết toàn bộ điều kiện ở cấp file và rule, không khẳng định mọi dòng trong cùng file đều là lỗi mới.

Ví dụ [PR 61 của nhóm SEAL](https://github.com/Miniks040506/SWP391-SEAL-Software-Engineering-Hackathon-Management-System/pull/61) thay đổi màu trong một biểu thức ba ngôi lồng nhau ở EventPrizesCard.tsx. Số vị trí của rule này vẫn là 2 ở cả BASE và HEAD. Hồ sơ 0f4527499b22856 được gán 0, đồng thời được đưa vào danh sách đối soát. Khi sửa một vi phạm và tạo một vi phạm khác trong cùng file, phép đếm cũng có thể cho 0. Nếu hội đồng muốn đo mọi vi phạm mới thì cần gán nhãn khác theo từng vị trí, giữ nguyên V1 để truy vết.

## Mức độ độc lập

- Quy tắc gán nhãn được ghi trong [PROTOCOL.md](PROTOCOL.md) và [khóa trước lượt chạy mới](lock.json). Lượt này dùng danh sách mù, SHA và đối tượng Git, không dùng điểm 4C, tác giả hoặc đầu ra DevCARE. Hai phiếu gốc vẫn để trống. Đọc ngoài quy trình phần mềm DevCARE, không thực thi mã sinh viên.
- [TypeScript Compiler API](reference.cjs) và [Oxc](oxc.cjs) phân tích riêng toàn bộ 4.023 lượt file thay đổi, tương ứng 5.595 tổ hợp đuôi tệp và mã Git blob sau loại trùng ở hai phiên bản, bao gồm bản trống. Hai bên trùng vị trí và loại vi phạm theo [phép kiểm](label.py). Đã đối chiếu mã blob, ngữ cảnh không đổi trong từng hunk và [18 ví dụ đối chứng trên 3 parser](controls.json) cùng 7 trường hợp so sánh diff. Ví dụ đối chứng không tính vào 701 PR.
- [Tree-sitter](independent.py) là phép kiểm phụ. Có 355 đầu vào gặp lỗi cú pháp theo parser này, ví dụ ký tự & trong JSX. Nó kiểm tra đủ hai phiên bản trên 539 PR. Với phần phân tích được, không thấy bất đồng so với hai parser chính. Không lấy lỗi phân tích làm nhãn 0. [Thống kê kỹ thuật](technical.json).
- Mã kiểm tra được viết trong cùng một đợt nghiên cứu. Các cách kiểm tra dùng chung quy tắc, mã nguồn và diff Git. Chúng độc lập với điểm C4 về dữ liệu đầu vào, không phải các người chấm độc lập. Lượt chọn mẫu cũ đã yêu cầu hai công cụ khác đồng thuận, nên có thiên lệch về trường hợp dễ phân tích. Sau khi [khóa kết quả](frozen.json), đối chiếu thấy nhãn PR trùng sàng lọc cũ ở 701 hồ sơ. Không được báo cáo đây là accuracy 100%.
- Định nghĩa một tiêu chí khách quan và viết bộ kiểm tra riêng là ứng dụng ý tưởng oracle theo đặc tả trong [Barr và cộng sự, IEEE TSE 2015](https://coinse.github.io/publications/pdfs/Barr2015qd.pdf). Đây là cơ sở phương pháp, không phải nghiên cứu xác nhận ba quy ước này dự báo lỗi. [ACM SIGSOFT Empirical Standards](https://www2.sigsoft.org/EmpiricalStandards/docs/standards) hướng dẫn minh bạch cách khai thác kho, quy trình gán nhãn và độ tin cậy giữa người chấm.

## Tự kiểm chứng trong nhóm

Đề xuất ít nhất hai người, ưu tiên thành viên chưa xem nhãn và không trực tiếp lập trình bộ chấm. Mỗi người chỉ nhận một tệp [Reviewer-A.html](Reviewer-A.html) hoặc [Reviewer-B.html](Reviewer-B.html) trước khi đối soát. Mở bằng trình duyệt. Hai phiếu chứa cùng hồ sơ theo hai thứ tự khác nhau, không hiển thị điểm, kết quả tự động, hay lý do chọn. Liên kết tới GitHub cần mạng. Mỗi người tự đọc, ghi minh chứng, lưu nháp và xuất kết quả. Giữ riêng bản gốc trước khi thảo luận. Nếu cả nhóm đã xem đáp án thì công khai giới hạn này và mời người chưa xem thực hiện phần kiểm tra mù.

Có hai mức tuyên bố. Để có nhãn người chấm cho toàn bộ bộ dữ liệu, chuyển cả hai phiếu sang 701 PR. Với kiểm toán mẫu, chỉ được công bố kết quả kiểm toán trên mẫu. Không suy ra mọi PR đều đã được người đánh giá xác nhận.

**Mẫu kiểm toán đề xuất gồm 113 PR mỗi người.** Lấy toàn bộ 58 PR được [cảnh báo cần đọc ngữ cảnh](flags.csv), trong đó có 24 nhãn 0. Các cảnh báo đến từ dấu hiệu thay đổi biểu thức khi số lượng không tăng hoặc tăng nhưng điểm đầu không ở dòng thêm. Đây là tín hiệu rà soát, chưa phải lỗi gán nhãn. Cộng 55 PR lấy ngẫu nhiên không hoàn lại từ 643 PR còn lại, theo thứ tự băm với seed cố định từ danh sách đầu vào. [Danh sách chọn](audit-selection.csv) chỉ dành cho người điều phối.

Ngưỡng 5% là lựa chọn thiết kế của đợt này. Nếu có ít nhất 33 nhãn sai trong 643 PR còn lại, xác suất bỏ sót tất cả khi lấy ngẫu nhiên 55 PR là tối đa C(610,55)/C(643,55) ≈ 4,83%, giả định người đánh giá sẽ nhận ra từng lỗi được lấy mẫu. Lấy 54 PR cho xác suất khoảng 5,12%. Đây là tính toán thiết kế, không phải kết quả độ chính xác. Không gộp thẳng hai tầng để ước lượng tỷ lệ sai trên 701 PR. Nếu phát hiện bất đồng, phân xử bằng diff và bằng chứng theo quy ước, rà lại toàn bộ nhóm trường hợp cùng nguyên nhân và phát hành phiên bản đã sửa.

Sau khi có hai CSV, chạy `python agreement.py reviewed-A.csv reviewed-B.csv`. Script báo số cặp hợp lệ, tỷ lệ đồng thuận và Cohen’s κ trước phân xử, tách theo rule và PR. Chỉ dùng cặp có đủ phạm vi và quyết định xác định. Nếu mẫu không có biến thiên cần thiết, κ để trống. [Script](agreement.py) tách bất đồng và khác biệt với máy để phân xử riêng. Đến nay chưa có hai CSV đã chấm, do đó chưa có κ hoặc precision/recall do người xác nhận.

## C4 và phạm vi tuyên bố

Dùng [D-replay.csv](D-replay.csv) cho 629 PR đích từ 11 nhóm. [12.386 liên kết lịch sử](links.csv) được kiểm tra cùng kho, cùng người mở, merge trước mốc mở PR hiện tại. Một PR có thể đóng góp cho nhiều lần đánh giá về sau. D được dựng lại bằng nhãn V1 và trùng giá trị mô phỏng trước. Không có chứng cứ các nhãn này đã được ghi nhận tại thời điểm review cũ. Bộ dữ liệu chỉ gồm PR đã merge, một commit, đã qua bộ lọc; không đại diện mọi PR sinh viên.

Khi so sánh C4 cần tách nhóm kiểm định khỏi nhóm chọn công thức, giữ cùng C1–C3 và policy, kiểm tra trùng lặp giữa đầu vào và mục tiêu, báo cáo chênh lệch cùng khoảng bất định theo nhóm. Nếu thay nhãn sau phân xử phải tính lại D. Chưa chọn công thức trong đợt này.

## Tái lập

Từ thư mục này, dùng kho Git và bảng đầu vào tại ../c4-students-20261215. Dùng Python 3.12, Git và Node. Phiên bản đã dùng gồm TypeScript 5.9.3, rolldown 1.2.15, tree-sitter 0.25.2, tree-sitter-javascript 0.25.0, tree-sitter-typescript 0.23.2. Các thư viện Node chỉ dùng làm parser. Thư mục .deps là phần cài riêng cho nghiên cứu. Trong bản sao mới chạy common.py, independent.py, oxc.py, controls.py, label.py, join.py và forms.py theo thứ tự. Không chạy đè bản lưu trữ khi kiểm chứng. test_forms.cjs mô phỏng thao tác trên DOM, không tạo bản chấm của người thật. Bộ tệp không gồm mã nguồn của sinh viên trong các phiếu. Các liên kết và định danh vẫn truy ngược được tới PR, chỉ trình bày tổng hợp khi công khai.
