# DevCARE-SE · Quyết định bàn giao 4C v1

**15/12/2026 · Bản nghiên cứu dành cho nhóm.** Đủ cơ sở triển khai thử một chính sách ưu tiên review quy ước JS/TS. Core chưa thay đổi. Điểm 0,85 biểu thị mức ưu tiên HIGH theo bản v1. Không suy ra 85% xác suất có bug, mức nghiêm trọng nghiệp vụ hoặc năng lực của sinh viên.

[Đặc tả BE và FE](TICH-HOP.md) · [Phiếu PR có lịch sử](examples/F04-32.json) · [Phiếu chưa có lịch sử](examples/F21-44.json) · [Kiểm chứng và giới hạn](KIEM-CHUNG.md)

## Bốn quyết định

| Vấn đề | Chốt cho lần tích hợp đầu | Căn cứ |
|---|---|---|
| Dữ liệu chuẩn | Khóa 629 PR thuộc 11 kho làm mốc chung cho PR mới. Không tính lại theo hàng đợi đang mở. | [Phân phối](reference.json), [dữ liệu đầu vào](cases.csv), [phiên bản và SHA-256](policy.json) |
| Sinh viên mới | Với từng rule chưa có vị trí lịch sử, lấy tỷ lệ của rule đó từ bộ chuẩn. Ghi rõ nguồn chung. Nếu đã xác minh có lịch sử thì dùng dữ liệu cá nhân cho rule tương ứng. | [Thử nghiệm trên PR đầu và khi che lịch sử](cold.csv) |
| Phân mức | Dùng trung vị, phân vị 80 và 90 của điểm tham chiếu. Chốt mốc dưới MEDIUM **0,496007**, HIGH **0,780555**, CRITICAL **0,891899**. Điểm bằng mốc thuộc mức cao hơn. | [Hạng 315, 504 và 567](ordered.csv), [ngân sách](review-budget.json) |
| Giải thích | BE trả dữ liệu thô, cách chuẩn hóa, nguồn lịch sử, đóng góp, chứng cứ file/dòng, mức trước và sau chính sách. FE phân quyền và trình bày lại. | [Hợp đồng](contract.d.ts), [mẫu trao đổi](examples/), [kiểm thử](verify.cjs) |

## Cách trình bày trước hội đồng

> Nhóm dùng 4C để chọn thứ tự xem PR theo ba quy ước lập trình. Với từng PR, thầy cô có thể kiểm tra số dòng, điểm rẽ nhánh, vị trí áp dụng quy ước và lịch sử đã có khi PR mở. Mỗi số đều truy được về phép đếm hoặc quyết định của nhóm. Nhóm kiểm tra khả năng xếp hạng bằng cách giữ riêng từng kho, rồi kiểm tra lại theo thời gian. Chúng em báo riêng kết quả của toàn mẫu và bằng chứng của từng PR.

**Một phép tính thực tế.** [F04 #32](examples/F04-32.json) được đối chiếu với 613 PR ngoài F04 để kiểm thử. Số liệu trên phiếu là số hồi cứu. Không thay mẫu số bằng 629 khi tái hiện ví dụ này.

| Thành phần | Phép tính | Đóng góp vào tổng |
|---|---|---:|
| C1 | 201 dòng thay đổi. Có 360 PR thấp hơn và 0 bằng. Lấy 360/613 × 0,32 | 0,18792822 |
| C2 | 24 điểm rẽ nhánh. Lấy (410 + 2/2)/613 × 0,24 | 0,16091354 |
| C3 | 17 vị trí áp dụng rule. Lấy (264 + 5/2)/613 × 0,18 | 0,07825449 |
| C4 | PR #29, #30, #31 đã merge. L = 3 × 19/24 + 14 × 11/42 + 0 × 1/29 = 6,041667. Lấy L/(1+L) × 0,26 | 0,22307692 |

Tính trước khi làm tròn cho **0,650173 · MEDIUM**. Riêng F04 dùng mốc MEDIUM 0,492542 và HIGH 0,781825 trong [lần giữ riêng kho này](calibration.csv). Minh chứng V1 là no-nested-ternary tại MemberOfferSection.jsx dòng 73, số vị trí vi phạm trong file tăng từ 0 lên 1. Nhãn hiện tại dùng để đối chiếu sau khi tính. 17 vị trí C3 không đồng nghĩa 17 vi phạm.

**Vì sao giữ C4?** Trên [629 PR chính](ranking.csv), AP trung bình theo kho tăng từ 0,8932 khi bỏ C4 lên 0,9082. Khi chỉ lấy khoảng 10% mỗi kho, số PR dương tăng từ 62 lên 63 trong 69 lượt. Đổi lịch sử cá nhân thành tỷ lệ chung cho mọi PR cho AP 0,9007. Lợi ích riêng của cá nhân hóa chưa lặp lại theo thời gian. Trên hai kho phụ, 4C có AP 0,5798 so với 0,5852 khi bỏ C4. Giữ C4 với vai trò hỗ trợ, không dùng điểm để chấm sinh viên.

**Mức tin cậy có thể báo cáo.** Trên lát cắt thời gian, nhóm HIGH và CRITICAL chứa 39 PR dương trong 43 PR, tìm được 39 trong tổng 90 PR dương. Vì thế ưu tiên xem trước có ích nhưng bỏ qua phần còn lại sẽ bỏ sót 51 PR dương. [Số đếm theo mức](levels.csv) và [khoảng bất định AP](intervals.csv) áp dụng cho tập đánh giá. Không gắn phần trăm tin cậy cho từng PR.

**Điểm dừng.** Có thể bàn giao đặc tả, bộ chuẩn và kiểm thử cho nhóm. Hiệu quả trên người review, PR nhiều commit và nhóm sinh viên mới hoàn toàn vẫn cần được kiểm tra sau triển khai. Chưa có xác nhận độc lập bằng người về nhãn V1. Không tuyên bố bộ ngưỡng hoặc trọng số tối ưu.

