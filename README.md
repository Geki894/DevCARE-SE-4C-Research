# DevCARE-SE · Nghiên cứu 4C để ưu tiên review pull request

**Hệ thống đánh giá rủi ro theo ngữ cảnh lập trình viên và hỗ trợ review code cho sinh viên Kỹ thuật Phần mềm**

Bản bàn giao nghiên cứu ngày 15/12/2026 · Phiên bản `4c-v1-20261215` · Chưa tích hợp vào core.

**Nếu thời gian review có hạn, nên đọc PR nào trước và cần xem ở đâu?** Nhóm dùng điểm 4C để sắp thứ tự, dùng bằng chứng tại file và dòng để kiểm tra vi phạm. Phạm vi hiện tại gồm ba quy ước JS/TS là `curly`, `no-nested-ternary` và `object-shorthand`.

> **Quyết định đề xuất cho team**
>
> Giữ phép cộng 4C và trọng số kế thừa. Đổi cách đo từng thành phần, thay các trần cố định bằng phân phối tham chiếu và tách mức ưu tiên khỏi bằng chứng vi phạm. Với bản này, **0,85 thuộc mức HIGH**. Chưa có cơ sở diễn giải thành 85% khả năng PR có bug hay vi phạm quy ước.

[Đọc bản chốt](artifacts/devcare-handoff-20261215/BAN-GIAO.md) · [Kiểm tra số liệu](artifacts/devcare-handoff-20261215/KIEM-CHUNG.md) · [Đặc tả BE và FE](artifacts/devcare-handoff-20261215/TICH-HOP.md) · [Xem lịch sử nghiên cứu](NGHIEN-CUU.md)

## 1. Hội đồng yêu cầu gì?

> “Phải thể hiện được cụ thể các thông tin minh chứng các con số đánh giá rủi ro của một pull-request, thể hiện độ chính xác/độ tin cậy của kết quả; trình bày metric đánh giá cụ thể;”

| Câu hỏi khi bảo vệ | Cách trả lời và bằng chứng nên mở |
|---|---|
| Vì sao PR này được chấm từng ấy điểm? | Từ diff và lịch sử trước lúc mở PR, tính từng C, nhân trọng số rồi cộng. Mở [phiếu F04 #32](artifacts/devcare-handoff-20261215/examples/F04-32.json) và tính lại theo mục 3. |
| Con số có phản ánh vi phạm thật không? | Đối chiếu với [quy tắc gán nhãn V1](artifacts/c4-reference-20261215/PROTOCOL.md), sau đó chỉ đúng file, rule, dòng, số lần ở BASE và HEAD. [Kiểm toán kỹ thuật](artifacts/c4-audit-113-20261215/KET-LUAN.md) nêu cả những trường hợp phép đo dễ bỏ sót. |
| Hệ thống hiệu quả đến đâu? | Đo chất lượng thứ tự bằng AP, số PR tìm đúng và bỏ sót bằng precision, recall tại ngân sách review. Mở [bảng đánh giá](artifacts/devcare-handoff-20261215/ranking.csv) và [khoảng bất định](artifacts/devcare-handoff-20261215/intervals.csv). |
| Tại sao phải cộng C4? | Trên cùng từng PR, giữ C1–C3 và nhãn rồi bỏ C4. Sau đó thay lịch sử cá nhân bằng tần suất chung để tách lợi ích của cá nhân hóa. Xem [kết quả từng kho](artifacts/devcare-handoff-20261215/by-repo.csv). |
| Chưa có lịch sử thì có bị đánh giá bất lợi không? | Hiển thị nguồn tham chiếu chung theo rule. Không gán một mức phạt cố định cho sinh viên mới. Mở [F21 #44](artifacts/devcare-handoff-20261215/examples/F21-44.json). Chưa kiểm định công bằng giữa các nhóm sinh viên. |

## 2. Core cũ và phương án mới khác gì?

Đối chiếu với [cấu hình sản phẩm trước thay đổi](sources/risk-policy-before.json) và [mã tính điểm BE tại commit 2a006f49](https://github.com/VinhTimoon/DevCare-BE/blob/2a006f49c357f056347091ff3d70c67927232d15/src/modules/risk/risk-policy.service.ts). Các liên kết mã sản phẩm cần quyền đọc kho tương ứng.

| Thành phần | Core cũ | Bản nghiên cứu v1 | Lý do thay đổi và mức cải thiện quan sát được |
|---|---|---|---|
| **C1 · Quy mô** | Dòng thêm + xóa, chia 300 rồi chặn ở 1 | Vẫn đếm dòng trong phạm vi JS/TS đã quy định, dùng phân vị giữa | [212/629 PR](artifacts/devcare-evidence-20261215/KET-LUAN.md) chạm trần 300. Khi chỉ dùng C1, xếp theo số dòng thô tìm được 59/69 PR dương so với 48/69 khi chặn và phá hòa theo thời gian. Phá hòa bằng số dòng thô cũng đạt 59/69. Lợi ích là giữ được thứ tự. |
| **C2 · Luồng điều khiển** | Phần tăng độ phức tạp nhận thức, trần 30 | Đếm điểm rẽ nhánh bắt đầu trên dòng thêm rồi lấy phân vị | Reviewer truy được từng vị trí. Trong [thử nghiệm trung gian](artifacts/devcare-four-20261215/uncertainty.csv), AP tăng khoảng 0,0083 so với cách đo trên toàn hàm. Đối chứng này khác C2 thực tế của BE. |
| **C3 · Phạm vi cần xem** | Cảnh báo được xác định là mới, trần 10 | Đếm mọi vị trí có thể áp dụng ba rule, kể cả vị trí viết đúng | Tách số vị trí cần kiểm tra khỏi kết luận vi phạm hiện tại. [Chênh AP khi thêm C3](artifacts/devcare-four-20261215/KET-LUAN.md) là +0,0015 với khoảng 95% từ −0,0007 đến +0,0039. Giá trị truy vết rõ hơn lợi ích xếp hạng. |
| **C4 · Ngữ cảnh tác giả** | Một trừ độ quen thuộc với file | Kết hợp vị trí trong PR với lịch sử vi phạm của cùng tác giả, cùng kho và cùng rule | Tránh giả định ít sửa file thì dễ vi phạm. Có thể truy lại từng PR lịch sử. Kết quả đối chứng của bản cuối ở mục 4. |
| **Mức và độ tin cậy** | Mức theo các trần 0,39 / 0,69 / 0,89. Trường confidence có thể bằng 0,5 hoặc 1 theo độ đầy đủ | Mốc phân vị có phiên bản, hiển thị độ đầy đủ riêng và báo hiệu quả trên tập kiểm tra | Phân biệt điểm của PR, mức sau chính sách, thứ tự hàng đợi và độ bất định của nghiên cứu. |

**Vì sao bỏ 300, 30, 10?** Nhóm tìm thấy chúng trong cấu hình. Chưa xác minh được nguồn khoa học xác lập ba ngưỡng đó cho đúng cách đo hiện tại. [Đối chiếu bài báo và cấu hình](artifacts/devcare-evidence-20261215/KET-LUAN.md) cũng cho thấy cách chuẩn hóa giữa các phiên bản khác nhau. C2 và C3 mới đã đổi đơn vị đo nên việc giữ nguyên các trần cũ cần một lập luận khác.

**Có thể nói v1 thắng toàn bộ core cũ chưa?** Chưa. [Vòng đầu](artifacts/c4-experiment-20261215/KET-LUAN.md) thiếu kết quả C3 SonarQube đủ điều kiện để chạy lại trọn vẹn core cũ trên cùng mẫu. Các mức cải thiện trong bảng thuộc từng phép đối chứng riêng. Không cộng các chênh lệch đó với nhau.

## 3. Một PR được chấm như thế nào?

```text
S = 0,32 × C1 + 0,24 × C2 + 0,18 × C3 + 0,26 × C4
```

[Trọng số công bố](artifacts/devcare-handoff-20261215/expert_mean_weights.json) là trung bình chuẩn hóa từ năm chuyên gia, mỗi người phân bổ 100 điểm cho định nghĩa gốc. Nhóm giữ chúng làm chính sách ban đầu. Không có phiếu cá nhân công khai để tái tính và chuyên gia chưa thẩm định lại các định nghĩa mới.

Với C1–C3, nếu đầu vào x bằng 0 thì thành phần bằng 0. Khi x dương, lấy **(số PR có giá trị nhỏ hơn x + một nửa số PR bằng x) / tổng PR tham chiếu**. [Công trình về phân phối giữa](https://www.ism.ac.jp/editsec/aism/pdf/10463_2008_Article_215.pdf#page=3) giải thích cách xử lý hòa. Quy ước cho x bằng 0 do nhóm đặt.

Với C4, mỗi rule có ba số cần chỉ được nguồn.

- **m** là số vị trí áp dụng trong PR hiện tại.
- **n** là số vị trí tương ứng trong các PR đủ điều kiện của cùng tài khoản và cùng kho, đã merge trước lúc mở PR này.
- **k** là số vị trí vi phạm trên dòng thêm thuộc các cặp file và rule có số vi phạm tăng trong lịch sử đó.

```text
q = (k + 1) / (n + 2)
L = tổng của m × q trên ba rule
C4 = L / (1 + L)
```

Cách làm trơn theo [quy tắc Laplace](https://www.cs.toronto.edu/~ilya/cox1946.pdf#page=11) tránh tỷ lệ cực đoan do quá ít quan sát. Khi xác nhận n bằng 0, lấy cặp k và n từ [bộ chuẩn riêng theo rule](artifacts/devcare-handoff-20261215/reference.json). Nếu hệ thống mất quyền hoặc thiếu dữ liệu, trả `UNDETERMINED`. Lỗi thu thập dữ liệu không cho phép kết luận người đó chưa có lịch sử.

**Vì sao dùng L/(1+L)?** Nhóm chọn một đơn vị L làm mốc giữa để L = 1 cho C4 = 0,5. Hàm tăng dần và bị chặn dưới 1. Trong [lần so sánh công thức](artifacts/devcare-c4-context-20261215/KET-LUAN.md), dạng tích từng thử có 167/629 trường hợp vượt 0,99, dạng mới có 0/629. Đây là đối chứng với một công thức thử nghiệm trung gian. Khi L rất lớn, hàm mới vẫn có thể bão hòa.

### Ví dụ nên trình diễn · F04 #32

Để kiểm tra khả năng chuyển kho, nhóm loại toàn bộ F04 khỏi tập chuẩn, còn 613 PR. [Phiếu gốc](artifacts/devcare-handoff-20261215/examples/F04-32.json) chứa hai SHA, vùng dòng thay đổi, tọa độ AST và các PR lịch sử #29, #30, #31.

| Thành phần | Dữ liệu và phép tính | Điểm đóng góp |
|---|---|---:|
| C1 | 201 dòng thay đổi. 0,32 × 360/613 | 0,18792822 |
| C2 | 24 điểm rẽ nhánh. 0,24 × (410 + 2/2)/613 | 0,16091354 |
| C3 | 17 vị trí. 0,18 × (264 + 5/2)/613 | 0,07825449 |
| C4 | L = 3 × 19/24 + 14 × 11/42 + 0 × 1/29. Lấy 0,26 × L/(1+L) | 0,22307692 |

Cộng trước khi làm tròn được **0,650173 · MEDIUM** theo [mốc của lần loại F04](artifacts/devcare-handoff-20261215/calibration.csv). Kiểm tra sau khi chấm cho thấy `no-nested-ternary` tại `MemberOfferSection.jsx` dòng 73, số vi phạm trong file tăng từ 0 lên 1. C3 bằng 17 chỉ có nghĩa là có 17 vị trí áp dụng quy ước.

## 4. Đo hiệu quả và độ tin cậy

**Nhãn tham chiếu V1** bằng 1 khi có ít nhất một cặp file và rule mà số vi phạm tại HEAD lớn hơn BASE và có vị trí vi phạm bắt đầu trên dòng thêm. Nhãn bằng 0 chỉ cho biết điều kiện đó không xảy ra. [Quy trình gán nhãn](artifacts/c4-reference-20261215/PROTOCOL.md) tách khỏi điểm 4C. [Kiểm toán 113 PR](artifacts/c4-audit-113-20261215/KET-LUAN.md) dùng một chương trình riêng để kiểm tra kỹ thuật. Không có hai người gán nhãn độc lập.

Trong [701 PR chính](artifacts/devcare-handoff-20261215/cases.csv), 629 PR có lịch sử dùng để so sánh, 35 PR đầu quan sát được dùng thử tình huống chưa có lịch sử và 37 PR khác chỉ bổ sung lịch sử. Có 269 PR dương trong 629 PR so sánh. Giữ riêng từng kho trong 11 kho, dựng chuẩn từ 10 kho còn lại rồi chấm kho đã giữ riêng.

| Kiểm tra | AP bỏ C4 | AP dùng tần suất chung thay cá nhân | AP 4C v1 | Số PR dương trong lượt review đầu, bỏ C4 → v1 |
|---|---:|---:|---:|---:|
| Giữ riêng từng kho, 629 PR | 0,8932 | 0,9007 | **0,9082** | 62/69 → 63/69 |
| Chia theo thời gian, 189 PR | 0,8509 | 0,8606 | **0,8569** | 19/23 → 19/23 |
| Hai kho phụ, 105 PR | 0,5852 | 0,5331 | **0,5798** | 6/12 → 6/12 |

Nguồn gồm [bảng tổng hợp](artifacts/devcare-handoff-20261215/ranking.csv), [từng PR](artifacts/devcare-handoff-20261215/evaluations.csv) và [từng kho](artifacts/devcare-handoff-20261215/by-repo.csv). Tập 189 nằm trong 629 PR. Hai kho phụ có bằng chứng môn học gián tiếp. Không cộng ba dòng để báo cỡ mẫu.

- **Average Precision (AP)** đo chất lượng xếp hạng toàn danh sách. Trong mỗi kho, lấy trung bình precision tại ngưỡng điểm của từng PR dương, các PR hòa điểm dùng chung ngưỡng. Sau đó lấy trung bình đều trên các kho có đủ hai lớp.
- **Precision tại ngân sách 10%** bằng 63/69. Nếu chọn khoảng 10% PR đầu mỗi kho, có 63 PR dương trong 69 lượt. Ngân sách làm tròn lên ở từng kho.
- **Recall tại cùng ngân sách** bằng 63/269. Còn 206 PR dương ngoài danh sách ngắn. Không tự động bỏ review PR điểm thấp.
- **Độ bất định** của AP 4C trên mẫu chính được mô tả bằng [khoảng bootstrap 95%](artifacts/devcare-handoff-20261215/intervals.csv) từ 0,8451 đến 0,9615. Nhóm lấy mẫu lại theo kho, giữ nguyên điểm đã chấm, 20.000 lượt. Khoảng này không dùng làm độ tin cậy riêng cho một PR.

**Kết luận về C4.** Trên mẫu chính, chênh AP so với bỏ C4 là +0,0150, khoảng 95% từ +0,0083 đến +0,0220. So với thay mọi lịch sử cá nhân bằng dữ liệu chung, chênh lệch còn +0,0075. Theo thời gian, chênh lệch thứ hai là −0,0037 với khoảng từ −0,0275 đến +0,0161. Có cơ sở thử C4 để hỗ trợ reviewer. Chưa chứng minh được phần cá nhân hóa cải thiện ổn định trên mọi dự án.

**Tại sao không khởi tạo 0,5 cho người mới?** Trong 35 PR đầu, 32 PR có vị trí áp dụng. [Sai số bình phương trung bình theo vị trí, lấy trung bình đều từng PR](artifacts/devcare-handoff-20261215/cold.csv) giảm từ 0,25000 xuống 0,06921 khi dùng chuẩn theo rule. Dùng lịch sử người khác trong kho đạt 0,06489 trên mẫu nhỏ này. Nhóm chọn chuẩn chung vì vẫn dùng được khi cả kho mới và cho kết quả tốt hơn trong thử nghiệm che lịch sử trên mẫu chính. Sai số này đánh giá q ở cấp vị trí, tách biệt với AP của PR.

## 5. Ngưỡng nào đưa vào sản phẩm?

Khóa [bộ tham chiếu 629 PR](artifacts/devcare-handoff-20261215/reference.json) và [phiên bản chính sách](artifacts/devcare-handoff-20261215/policy.json) cho PR mới sau khi kích hoạt. Không tính lại mốc theo hàng đợi đang mở.

| Ưu tiên thuần 4C | Khoảng điểm | Căn cứ lấy mốc dưới |
|---|---|---|
| LOW | S < 0,496007 | Từ 0 |
| MEDIUM | 0,496007 ≤ S < 0,780555 | P50, hạng 315 |
| HIGH | 0,780555 ≤ S < 0,891899 | P80, hạng 504 |
| CRITICAL | 0,891899 ≤ S ≤ 1 | P90, hạng 567 |

Tra [dãy điểm đã sắp xếp](artifacts/devcare-handoff-20261215/ordered.csv) theo [phân vị thực nghiệm loại 1](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html), lấy hạng làm tròn lên của p × 629. P80 và P90 dựa trên [ngân sách 20% và 10% hiện có](artifacts/devcare-handoff-20261215/review-budget.json). P50 là lựa chọn thiết kế để chia hai nhóm thấp hơn. Các mốc phục vụ phân bổ lượt xem, chưa được tối ưu hóa theo chi phí bỏ sót.

Trong [kiểm tra theo thời gian](artifacts/devcare-handoff-20261215/levels.csv), HIGH và CRITICAL có 39 PR dương trên 43 PR, nhưng chỉ tìm được 39/90 PR dương. Lần thử đó dùng mốc học từ [439 PR trước thời điểm chia](artifacts/devcare-handoff-20261215/calibration.csv). Không dùng 39/43 để quảng bá hiệu quả của ba ngưỡng phát hành trên dữ liệu tương lai.

## 6. Những giới hạn cần nói thẳng khi bảo vệ

1. Điểm đo ưu tiên review cho ba quy ước JS/TS. Không dự báo lỗi nghiệp vụ, bảo mật, mọi lỗi lập trình hay năng lực sinh viên.
2. V1 có thể bỏ sót lỗi mới thay lỗi cũ khi tổng số không tăng. Nhãn và đặc trưng có chung phạm vi cú pháp. Kiểm tra bằng nhiều chương trình chưa thay thế đánh giá độc lập của con người.
3. Tập chính chọn PR đã merge, một commit và HEAD ổn định. Kết quả có thể khác với PR nhiều tác giả, PR chưa merge, kho mới và dự án dùng ngôn ngữ khác.
4. C2, C3 và C4 có thể cùng chịu ảnh hưởng của quy mô PR. Trọng số kế thừa và hằng số trong C4 là quyết định thiết kế. Chưa có căn cứ coi chúng là tối ưu.
5. Nhóm đã khảo sát nhiều công thức trên dữ liệu này. Khoảng bootstrap chưa điều chỉnh việc chọn công thức. Chưa đo thời gian review tiết kiệm được hoặc hiệu quả thực tế trên người dùng.
6. Nghiên cứu chưa chứng minh toàn bộ core mới tốt hơn core cũ. Để xác nhận trước khi mở rộng, cần đánh giá trên nhóm sinh viên chưa tham gia chọn công thức và đối soát nhãn với người review.

## 7. Nhóm triển khai cần làm gì?

- **BE** dùng [hợp đồng dữ liệu](artifacts/devcare-handoff-20261215/contract.d.ts), khóa phiên bản và SHA, giữ số thô, nguồn từng rule và từng đóng góp. C4 mới đã cùng chiều rủi ro, không đảo lần nữa. Lưu riêng mức thuần 4C, mức sau chính sách và ưu tiên hàng đợi.
- **FE** hiển thị “Cách tính”, file/dòng, bằng chứng BASE và HEAD, lý do nâng mức và nguồn lịch sử. Không đổi score hay confidence thành phần trăm. Giữ phân quyền ẩn điểm và lịch sử cá nhân, kể cả dữ liệu có thể dùng tính ngược.
- **QA** chạy [bộ đối chiếu](artifacts/devcare-handoff-20261215/vectors.json), [mẫu JSON](artifacts/devcare-handoff-20261215/examples/) và [điều kiện nghiệm thu](artifacts/devcare-handoff-20261215/TICH-HOP.md). Kiểm tra điểm đúng biên, nguồn hỗn hợp, mất dữ liệu, HEAD thay đổi và quyền sinh viên.

### Chạy lại trên máy sau khi clone

Tại thư mục gốc, dùng Python 3.12 và Node.js 24 như môi trường đã thử. Không cần cài thư viện Python hay tải repo sinh viên để chạy quy trình này.

```sh
python -B verify.py
```

[Lệnh kiểm tra](verify.py) đối chiếu SHA-256, trích lại dữ liệu vào thư mục tạm, tính lại điểm và chạy bộ đối chiếu JavaScript. Quy trình sử dụng dữ liệu đã trích từ Git. [Danh mục nghiên cứu](NGHIEN-CUU.md) ghi rõ các bước lịch sử cần môi trường gốc.

**Dùng nội bộ.** Một số hồ sơ có tên kho, SHA, đường dẫn và số PR có thể truy ngược về tác giả. Không công khai dữ liệu này hay dùng thứ hạng để chấm điểm sinh viên.
