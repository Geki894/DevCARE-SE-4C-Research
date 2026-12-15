# DevCARE-SE · Giải thích thứ tự review và bằng chứng quy ước

**Đề xuất ngày 15/12/2026** — Bỏ ba trần cố định trong bản nghiên cứu. Xếp ưu tiên theo số dòng thay đổi trong phạm vi đã chọn. Hiển thị độ phức tạp của hàm, bằng chứng vi phạm và lịch sử tác giả riêng. Chưa có bằng chứng đủ mạnh để cộng điểm phạt cho người ít kinh nghiệm. Đây là thay đổi cách định nghĩa sản phẩm ở bản thử nghiệm. Core BE và FE đang chạy vẫn giữ phiên bản cũ.

[Mở phiếu 629 PR](review.html) · [Dữ liệu một PR](example.json) · [Hàm tính](evidence-core.cjs) · [Kế hoạch trước lượt so sánh](PROTOCOL.md)

## 1. Truy nguồn

[Cấu hình nghiên cứu cũ](D:/Year2026/Summer2026/Paper/crawlDataset/risk-config.json#L2) có chế độ tự động P75 và dự phòng thủ công 300/30/10. [Cấu hình sản phẩm](../../DevCare-BE/config/risk-policy.json#L35) dùng trực tiếp ba số này. Chưa tìm thấy công trình gốc xác lập chúng cho đúng các đại lượng của DevCARE-SE. [Báo cáo đánh giá cũ](D:/Year2026/Summer2026/Paper/crawlDataset/Real_Project/DevCare-BE/docs/STAGE1_PRODUCT_CONFIG_VALIDATION_REPORT.md#L110) có thử bộ ngưỡng trên biến đại diện, với mục tiêu khác.

[Bản thảo DevCARE-SE](D:/Year2026/Summer2026/Paper/crawlDataset/DevCarePaper/main.tex#L94) và [mã của bài báo](D:/Year2026/Summer2026/Paper/crawlDataset/camera-ready-artifact/code/run_hybrid_experiment.py#L63) tính P90 ngoài khối được đánh giá. Đối chiếu lại cách chia theo thời gian từng kho trên [730 PR đã ẩn danh](D:/Year2026/Summer2026/Paper/crawlDataset/camera-ready-artifact/data/devcare_deidentified_730.csv) cho [kết quả sau](paper.json).

| Tập dùng để ước lượng | C1 · dòng thay đổi | C2 · độ phức tạp hàm | C3 · cảnh báo snapshot |
|---|---:|---:|---:|
| Train 371 PR | 873 | 159 | 6 |
| Development 505 PR | 965,8 | 159 | 6 |

C2 bài báo đo độ phức tạp cyclomatic của hàm liên quan. BE hiện tại đo phần tăng độ phức tạp nhận thức. C3 bài báo đếm cảnh báo ESLint trên phiên bản được phân tích. BE đòi [phát hiện mới qua SonarQube có đối chiếu BASE](../../DevCare-BE/src/modules/internal-workers/execution/worker-analysis-projector.ts#L380). Do đó không chép 159 và 6 sang BE. Không có đánh giá C3 SonarQube trên 629 PR này. Nghiên cứu cũ dùng hoạt động sửa đổi về sau, còn V1 đo tăng vi phạm quy ước.

## 2. Mỗi số trả lời một câu hỏi

Ví dụ F04, PR 32, mã 5ae60ce20dd3c67. [Đối chiếu chi tiết](example.json).

| Thành phần | Điều có thể kiểm tra | Vai trò |
|---|---|---|
| C1 | 178 dòng thêm + 23 dòng xóa = 201, hạng 7/16 trong kho | Xếp giảm dần theo tổng dòng. Bằng nhau thì ưu tiên mở trước, sau đó số PR nhỏ hơn |
| C2 | Tổng 82 điểm cyclomatic trên 15 hàm giao dòng thêm | Giải thích lượng logic cần đọc. Xem [từng hàm](functions.csv) |
| C3 | no-nested-ternary tăng từ 0 lên 1 tại MemberOfferSection.jsx, dòng 73 | Bằng chứng trực tiếp V1, xem [vị trí](../c4-reference-20261215/anchors.csv). Không dùng để dự đoán chính nhãn V1 |
| C4 | 2 trong 3 PR đủ điều kiện trước đó cùng tài khoản và kho có nhãn dương | Ngữ cảnh cho reviewer. Có thể xem [thời điểm merge và từng nhãn](../c4-reference-20261215/links.csv). Không suy ra xác suất cho PR hiện tại |

Phân vị hiển thị = 100 × (số PR thấp hơn + ½ × số PR bằng nhau) / số PR tham chiếu. Đây là phiên bản thực nghiệm của hàm phân phối giữa các giá trị đồng hạng theo [Ma, Genton và Parzen, 2011](https://www.ism.ac.jp/editsec/aism/pdf/10463_2008_Article_215.pdf#page=3). Hệ số ½ đặt giá trị ở giữa khối đồng hạng. Với PR trên, C1 có 360 thấp hơn và 0 bằng trong 613 PR của 10 kho khác, đạt 58,73%. C2 có 375 thấp hơn và 1 bằng, đạt 61,26%. Hai tỷ lệ này mô tả vị trí trong mẫu. Không dùng chúng làm xác suất vi phạm hay phân loại sinh viên. Phải đóng băng mẫu tham chiếu có trước khi triển khai. Nếu thiếu mẫu thì giữ số thô và để trống phân vị.

C2 mới dùng [bộ đếm của BE](../../DevCare-BE/src/common/ast-complexity.ts), mỗi hàm có cơ sở 1 cộng số nhánh theo quy ước của bộ đếm. [Tài liệu định nghĩa cyclomatic](https://docs.sonarsource.com/sonarqube-server/user-guide/code-metrics/metrics-definition) giải thích nguyên lý, chi tiết đếm phụ thuộc công cụ. Các hàm lồng nhau được xét riêng, ưu tiên production. Có [24 PR không có hàm giao dòng thêm](audit.json), hiển thị tổng rỗng bằng 0 cùng số hàm. Không áp dụng fallback cho mã ngoài hàm của bài báo. Không coi việc đo được thêm PR là tăng độ chính xác.

C3 mới trong phiếu là danh sách cặp file và quy tắc có mức tăng theo [đặc tả V1](../c4-reference-20261215/PROTOCOL.md), kèm vị trí trên dòng thêm. Ba quy tắc là curly, no-nested-ternary và object-shorthand. Có thể bỏ sót lỗi thay thế lỗi cũ khi số lượng không đổi. Nhãn do máy xác định, [đã đối chiếu kỹ thuật](../c4-audit-113-20261215/KET-LUAN.md), chưa có xác nhận của hai người. Không dùng sự khớp với chính V1 làm bằng chứng độ chính xác phát hiện lỗi. Lịch sử C4 cũng là mô phỏng hồi cứu. Không có lịch sử thì báo thiếu. Chưa kiểm chứng tác dụng của việc hiển thị C4 với người review.

## 3. Đo hiệu quả thay vì đặt mục tiêu 70%

Xếp trong mỗi kho, chọn 10% làm tròn lên. Tính Precision = số PR dương tìm được / số được chọn. Recall = số PR dương tìm được / tổng số dương. AP là tổng precision nhân phần tăng recall ở từng ngưỡng điểm. Lấy trung bình AP đều theo kho có cả hai lớp. Các số bên dưới đo việc ưu tiên PR, không đánh giá phát hiện bug, độ chính xác phân loại hay toàn bộ pipeline 4C.

| So sánh trên 629 PR, 269 dương | Dương / lượt review | Precision | Recall | AP |
|---|---:|---:|---:|---:|
| C1 chặn ở 300, phá hòa theo thời gian | 48/69 | 69,6% | 17,8% | 0,805 |
| C1 thô | 59/69 | 85,5% | 21,9% | 0,852 |
| C1 dùng P90 trên 10 kho khác | 59/69 | 85,5% | 21,9% | 0,847 |
| Trung bình phân vị C1 và C2 mới | 59/69 | 85,5% | 21,9% | 0,866 |
| Phân vị C1 và C2 mới theo tỷ lệ 32:24 cũ | 61/69 | 88,4% | 22,7% | 0,870 |

[Bảng đầy đủ gồm ngân sách 20%](summary.csv) · [Độ bất định](paired.csv) · [Theo kho](groups.csv) · [Theo PR](head-repo.csv)

- 212/629 PR chạm trần 300. Nếu phá hòa C1 cũ theo churn thay vì thời gian thì cũng đạt 59/69. Kết quả phụ thuộc cách phá hòa. Bỏ trần giúp duy trì thứ tự tự nhiên mà không cần thêm luật. 59/69 đồng thời có nghĩa còn 210/269 PR dương ngoài danh sách ngắn.
- Chênh AP của trung bình phân vị so với C1 thô là +0,0140, khoảng bootstrap 95% từ −0,0080 đến +0,0385. Với tỷ lệ 32:24, chênh +0,0179, khoảng từ −0,0013 đến +0,0393. Tỷ lệ lấy từ phân bổ chuyên gia trong [bài báo](D:/Year2026/Summer2026/Paper/crawlDataset/DevCarePaper/main.tex#L120). Chưa đủ cơ sở nói đó là tỷ lệ tối ưu. Theo tiêu chí đã đặt, giữ C1 thô làm thứ tự chính.
- Trên [355 PR ghép được hàm để đo C2 cũ](delta-repo.csv), 52 chạm trần 30. Giữ tỷ trọng C1 và C2 như cũ, thay 300/30 bằng phân vị giữa cho AP từ 0,8291 lên 0,8448, số dương ở đầu danh sách từ 32/40 xuống 31/40. Không có cơ sở nói bỏ 30 luôn cải thiện hiệu quả.
- [Kiểm tra thời gian](head-time.csv) dùng 439 PR đã merge trước 01/07/2026 06:30:02 UTC, bỏ một PR đang mở và xét 189 PR mở sau hoặc đúng mốc. C1 thô và cả hai phương án phối hợp đều đạt 17/23, tương ứng Precision 73,9% và Recall 17/90 = 18,9%. AP lần lượt 0,797, 0,821 khi chia đều và 0,817 theo tỷ trọng cũ. Với 6 kho đủ hai lớp trong 7 kho, kết quả có lợi cho phối hợp về AP ở lát cắt này. Tập thời gian nằm trong dữ liệu đã xem, chưa phải xác nhận độc lập.
- Khoảng phân vị từ 20.000 lượt lấy mẫu lại kho theo cặp, giữ cố định điểm đã tính. Kết quả thăm dò trên [mẫu tuyển chọn](../c4-students-20261215/KET-LUAN.md) gồm PR đã merge một commit. Chỉ [24 PR trong mẫu có thời gian mở giao nhau](../c4-experiment-20261215/checks.json). Chưa chứng minh hiệu quả hàng đợi trực tiếp, chi phí đọc tính theo phút hay năng suất cá nhân. PR lớn cũng có nhiều cơ hội chứa ít nhất một vi phạm.

## 4. Phạm vi bản thử nghiệm

Có thể trình bày cách suy ra từng con số và hiệu quả xếp hạng hồi cứu. Đề xuất này bỏ điểm tổng hợp chung, giữ ngữ cảnh tác giả dưới dạng thông tin lịch sử. Nếu yêu cầu đề tài bắt buộc ngữ cảnh tác giả làm thay đổi thứ tự, phần đó vẫn chưa được chứng minh. Bước kiểm chứng kế tiếp là giữ nguyên công thức và đo trên nhóm mới khi mở PR, lưu thời điểm có nhãn và so sánh reviewer được xem hoặc ẩn C4.

Bản mẫu là [mô-đun độc lập](evidence-core.cjs) và phiếu HTML ngoại tuyến. Không ghi đè policy, trạng thái thiếu dữ liệu, cảnh báo hay hàng đợi BE. Không có thay đổi production. HTML chứa đường dẫn file và định danh truy ngược được, chỉ dùng nội bộ.

Chạy trong bản sao cùng cấu trúc thư mục, dùng Python 3.12 có NumPy, Git, Node và thư viện TypeScript của BE, jsdom của FE. Lần lượt chạy python -B extract.py, python -B study.py, python -B build.py và node test.cjs. Có thể truyền đường dẫn crawlDataset làm đối số đầu cho study.py. [Trích xuất](extract.py) và [đo AST](head.cjs) đọc Git blob, không chạy code của sinh viên. [Phân tích](study.py) kiểm tra hồ sơ V1 và tính lại phân vị. [Dựng phiếu](build.py) đối chiếu kết quả từ [mã chạy thử](evaluate.cjs) với bảng độc lập. [Kiểm thử](test.cjs) duyệt cả 629 phiếu trong DOM và cộng lại kết quả xếp hạng.
