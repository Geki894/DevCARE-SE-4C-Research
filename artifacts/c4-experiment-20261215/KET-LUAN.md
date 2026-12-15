# DevCARE-SE · Thực nghiệm xếp hạng C4

**Kết luận ngày 15/12/2026 — Giữ C4 để giải thích ngữ cảnh tác giả. Chưa đủ bằng chứng để chọn A, B, C hay D làm hệ số tăng điểm rủi ro.** Chưa sửa core. Không có kết quả SonarQube đủ điều kiện cho C3 trong bộ dữ liệu này nên chưa thể kết luận về hệ thống 4C hoàn chỉnh.

## Câu hỏi của hội đồng

Khi chỉ review khoảng 10% PR mỗi kho, thêm C4 có giúp tìm thêm PR làm tăng vi phạm quy ước không? Theo [đặc tả V1](../c4-reference-20261215/PROTOCOL.md), nhãn dương yêu cầu số vi phạm tăng trong cùng file và có vị trí trên dòng thêm ở HEAD cho ít nhất một trong ba quy tắc curly, no-nested-ternary, object-shorthand. Đây là [nhãn cú pháp tự động đã đối chiếu](../c4-audit-113-20261215/KET-LUAN.md). Không có hai người gán nhãn độc lập. Nghiên cứu không đo xác suất có bug hay lỗi nghiệp vụ.

[Có 629 PR đích](pr.csv) thuộc 11 kho, 269 nhãn dương. 72 PR khác chỉ bổ sung lịch sử. Mỗi kho lấy số PR bằng 10% làm tròn lên, tổng cộng 69. Precision là số dương tìm được chia 69. Recall là số đó chia 269. AP đo chất lượng thứ tự trên toàn danh sách, tính tổng precision nhân phần tăng recall tại từng ngưỡng điểm, sau đó lấy trung bình đều 11 kho. AP cao hơn là tốt hơn. Các giá trị này không phải xác suất cho một PR riêng lẻ.

| Xếp hạng trên cùng 629 PR | Số dương trong 69 | Precision | Recall | AP trung bình |
|---|---:|---:|---:|---:|
| C1 theo ngưỡng 300 | 48 | 69,6% | 17,8% | 0,805 |
| C1 + A · số lần tác giả sửa file | 48 | 69,6% | 17,8% | 0,769 |
| C1 + B · tỷ lệ đóng góp trên file | 51 | 73,9% | 19,0% | 0,773 |
| C1 + C · số PR đã mở | 48 | 69,6% | 17,8% | 0,804 |
| C1 + D · tỷ lệ dương trước đó | 55 | 79,7% | 20,4% | 0,797 |
| Chọn công thức trên 10 kho khác rồi áp dụng cho kho còn lại | 47 | 68,1% | 17,5% | 0,784 |
| Số dòng thay đổi thô | 59 | 85,5% | 21,9% | 0,852 |

[Bảng chính và ngân sách 20%](summary.csv) · [Từng kho](by-repo.csv) · [Công thức được chọn mỗi lượt](selection.csv) · [Thứ hạng PR](ranks.csv).

### Vì sao chưa chọn D

- Trên toàn bộ thứ hạng, AP của C1+D thấp hơn C1 khoảng 0,008. Ở đầu danh sách, chênh lệch Precision là +10,14 điểm phần trăm, khoảng bootstrap 95% từ −1,85 đến +22,73. Dữ liệu vẫn tương thích với cả giảm lẫn tăng. Với ngân sách 20%, số dương tăng từ 96 lên 98 trong 132 lượt.
- Có [212 PR chạm trần C1](checks.json). 10/11 kho có đồng điểm tại ranh giới 10%. Khi phá hòa bằng thời gian mở, C1 đạt 48/69. Nếu phá hòa ngẫu nhiên, kỳ vọng Precision của C1 là 77,54% và C1+D là 79,42%, chênh 1,88 điểm phần trăm. Nếu [ưu tiên số dòng thay đổi khi đồng điểm](tie-break.csv), C1 đạt 59/69 và C1+D đạt 55/69. Phép kiểm tra cuối được bổ sung sau khi xem kết quả. Chưa thể quy lợi thế ban đầu cho lịch sử tác giả.
- Lần lượt để riêng một kho và chọn theo AP trên 10 kho kia, C được chọn 10 lần và D một lần. So với C1, AP giảm 0,020 với khoảng từ −0,066 đến +0,016. Precision giảm 1,45 điểm phần trăm với khoảng từ −7,25 đến +3,70. Đây là ước lượng thăm dò, chưa có tập xác nhận mới.

### Kiểm tra với C2

Trên [355 PR tính được C2](ast.csv), có 102 dương. C1+C2 đạt 32/40, thêm A, B, C, D lần lượt đạt 32, 31, 32, 32. C được chọn ở cả 11 lượt giữ kho, AP tăng từ 0,8291 lên 0,8375, chênh +0,0084 với khoảng từ −0,0024 đến +0,0200. Không có thêm PR dương ở cả hai ngân sách khi thêm C. Trong [274 PR không ghép hàm rõ ràng](checks.json) có 167 dương. Hai tập khác nhau đáng kể về tỷ lệ dương nên chỉ so sánh trong cùng tập. Phần matched trong bảng chính kiểm tra lại C1 trên đúng 355 PR.

### Minh họa một PR có thể kiểm tra lại

Ví dụ F04, PR 32, mã 5ae60ce20dd3c67. Chọn để minh họa phép tính sau thí nghiệm. Không dùng ví dụ này làm bằng chứng tổng quát.

| Thành phần | Dữ liệu và phép tính | Giá trị |
|---|---|---:|
| C1 | 201 dòng thêm và xóa / 300 | 0,67 |
| C2 | Tổng tăng độ phức tạp 27 / 30 | 0,90 |
| A | (35 × 1/2 + 21 × 1) / 56 trên hai file đã có lịch sử | 0,6875 |
| B | 1 − (1/2 + 0/3) / 2 | 0,75 |
| C | 1 / (1 + 10 PR mở trước) | 0,0909 |
| D | 2 dương / 3 PR đủ điều kiện đã merge trước | 0,6667 |

C1+C2 đóng góp 0,32 × 0,67 + 0,24 × 0,90 = 0,4304. Thêm 0,26 × D được 0,603733 sau làm tròn. Đây chỉ là tổng một phần dùng để xếp hạng. C3 còn thiếu. [Lịch sử file](../c4-students-20261215/data/F04-traces.json) · [Ba PR trước](../c4-reference-20261215/links.csv) · [Chỉ số và điểm](pr.csv).

Nhãn V1 bằng 1 vì no-nested-ternary tăng từ 0 lên 1 ở MemberOfferSection.jsx, bắt đầu tại dòng thêm 73. Có thể đối chiếu [vị trí cụ thể](../c4-reference-20261215/anchors.csv) và [bộ đếm hai phiên bản](../c4-reference-20261215/files.csv). Hai file cũ dùng cho A và B là MyPlanPage.jsx và LoginPage.jsx. Ví dụ này cho thấy cần trình bày rõ C4 bao phủ file nào.

## Giới hạn và quyết định tiếp theo

- Xếp hạng theo toàn kỳ trong từng kho. [Chỉ 24/629 PR có thời gian mở giao nhau](checks.json) với PR khác cùng kho trong mẫu, gồm 12 cặp và chỉ 5 cặp khác nhãn. Không suy ra hiệu quả điều phối hàng đợi trực tiếp. Mẫu đã lọc theo [điều kiện chọn PR](../c4-students-20261215/KET-LUAN.md).
- D dùng 12.386 liên kết cùng tài khoản, cùng kho, đã merge trước lúc mở PR đích. Đây là mô phỏng lịch sử. Không xác nhận được nhãn đã sẵn sàng lúc đó. A và B dùng file cũ, khác cách core xử lý file mới. Chuẩn hóa C theo 1/(1+s) do nghiên cứu chọn. Kết quả áp dụng cho đúng các công thức và trọng số đã thử.
- Đề xuất giữ thông tin quan sát được về tác giả và độ phủ lịch sử cho reviewer. Chưa có bằng chứng rằng ít sở hữu file làm tăng vi phạm. Muốn chốt đóng góp vào điểm, cần thu kết quả SonarQube có đối chiếu BASE/HEAD theo [điều kiện của core](../../DevCare-BE/src/modules/internal-workers/execution/worker-analysis-projector.ts#L380), kiểm tra quy tắc trùng với nhãn rồi so 3C và 3C+C4 trên cùng PR, cùng chính sách và nhóm mới. Không thay C3 bằng chính nhãn V1. Chưa thay ngưỡng 300 hay đưa công thức nào vào BE/FE.

## Cách tái lập

[Kế hoạch](PROTOCOL.md) · [Trọng số và ngưỡng](../../DevCare-BE/config/risk-policy.json) · [Ngân sách](../../DevCare-BE/config/review-budget.json) · [Phiên bản và SHA-256](manifest.json).

Dùng bản sao thư mục nghiên cứu cạnh hai tập đầu vào c4-reference-20261215 và c4-students-20261215, gồm kho Git cục bộ. BE ở commit 2a006f49c357f056347091ff3d70c67927232d15 với TypeScript 5.9.3. Chạy lần lượt python -B extract.py, python -B study.py và python -B verify.py từ bản sao. [Mã trích xuất](extract.py) kiểm tra SHA blob, [bộ phân tích](ast.cjs) chỉ đọc mã sinh viên dưới dạng văn bản, dùng hàm đo độ phức tạp và ghép hàm của BE. Phạm vi file và dòng theo V1. Không chạy pipeline thật hay áp dụng ngưỡng cảnh báo cuối. Trong pr.csv, các cột C1 và C12 là đóng góp đã nhân trọng số.

[Mã tính điểm](study.py) kiểm tra SHA-256 của bộ tham chiếu đã khóa. Khoảng mô tả lấy phân vị 2,5% và 97,5% của 20.000 lần lấy mẫu lại 11 kho theo cặp, seed 20261215. Giữ cố định lựa chọn từng lượt, không hiệu chỉnh cho nhiều so sánh. [Mã kiểm tra](verify.py) tính lại AP bằng duyệt từng PR dương, kiểm tra số trúng ở hai ngân sách và việc tách kho. Chỉ chia sẻ bảng tổng hợp khi trình bày công khai vì mã và đường dẫn có thể truy ngược tới dự án sinh viên.
