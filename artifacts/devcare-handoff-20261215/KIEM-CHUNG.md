# Căn cứ số liệu và giới hạn của 4C v1

## Những con số do ai quyết định?

| Số hoặc phép tính | Nguồn và giới hạn |
|---|---|
| 0,32 / 0,24 / 0,18 / 0,26 | [Kết quả nghiên cứu gốc](expert_mean_weights.json) là trung bình chuẩn hóa của năm chuyên gia phân bổ 100 điểm. Nhóm kế thừa làm chính sách. Chuyên gia đánh giá định nghĩa cũ. Phân bổ cá nhân không công bố nên không thể tái tính độc lập các trung bình này. |
| Một nửa số trường hợp bằng x | [Ma, Genton và Parzen, trang 229](https://www.ism.ac.jp/editsec/aism/pdf/10463_2008_Article_215.pdf#page=3) định nghĩa Fmid = F − 0,5p. Trên mẫu thực nghiệm ta được (less + equal/2)/N. Quy ước x = 0 trả 0 là quyết định riêng của nhóm để không cộng điểm khi không có cấu trúc. |
| (k+1)/(n+2) | [Quy tắc kế tiếp Laplace](https://www.cs.toronto.edu/~ilya/cox1946.pdf#page=11) tương ứng thêm một quan sát mỗi phía. Dùng để làm trơn tần suất vị trí. Vị trí trong cùng PR có thể phụ thuộc lẫn nhau. Không suy diễn xác suất PR từ q. |
| L/(1+L) | Thiết kế nhóm. L không âm, hàm tăng vì đạo hàm bằng 1/(1+L)², đạt 0,5 ở L = 1 và tiến dần tới 1. Hệ số 1 đặt mốc giữa tại một đơn vị tổng m × q. Không bảo đảm hết bão hòa khi L rất lớn. [Thử nghiệm dạng hàm trước đó](../devcare-c4-context-20261215/KET-LUAN.md). |
| P50, P80, P90 | P50 chia đôi phần trung tâm để gắn nhãn. P80, P90 tương ứng phía trên của [ngân sách 20% và 10%](review-budget.json). Đây là lựa chọn phân bổ lượt xem. Dùng [phân vị thực nghiệm type 1](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html) lấy hạng ceil(p × N) từ 1. |
| 6 chữ số thập phân | Giữ theo [quy tắc làm tròn hiện có](https://github.com/VinhTimoon/DevCare-BE/blob/2a006f49c357f056347091ff3d70c67927232d15/src/modules/risk/risk-policy.service.ts). Không thể hiện độ chính xác đo lường. |

**Tái lập ba mốc.** Tính lại 629 điểm với histogram chung, loại đóng góp của chính PR đang chấm khỏi [k,n] chuẩn nếu cần dự phòng. Sắp tăng dần trong [ordered.csv](ordered.csv). ceil(629 × 0,50) = 315, ceil(629 × 0,80) = 504 và ceil(629 × 0,90) = 567. Các điểm tại ba hạng lần lượt là 0,496007, 0,780555 và 0,891899. Không chia lại hàng đợi thành tỷ lệ cố định mỗi lần có PR mới. Mức có thể lệch tỷ lệ do hòa điểm và dịch chuyển phân phối. Muốn giới hạn số lượt thật, dùng ngân sách riêng.

## Dữ liệu nào trả lời câu hỏi nào?

[Trích xuất](extract.py) kiểm tra hash hồ sơ trước, tính lại các lần merge đi trước, đối chiếu số đếm lịch sử và nhãn với [nguồn được chốt](sources.json). [cases.csv](cases.csv) dùng mã thay cho danh tính. Không công bố công khai bộ này. Mỗi dòng có m0–m2 là số vị trí áp dụng và z0–z2 là số vị trí tham chiếu dương hiện tại theo thứ tự rule. y = 1 khi có ít nhất một vị trí dương. Chỉ lấy z của PR khác đã merge trước lúc mở để tính lịch sử. PR đang chấm không dùng z hiện tại làm đầu vào điểm.

- Nhóm chính có 701 PR, trong đó 629 PR có lịch sử để so sánh mô hình, 35 PR chưa có lần merge trước đó đủ điều kiện và 37 PR còn lại chỉ làm lịch sử. Hai kho phụ F10 và F31 có 105 PR so sánh và 7 PR chưa có lịch sử. Bằng chứng môn học của nhóm phụ gián tiếp. Không cộng gộp để công bố một tỷ lệ chung.
- Tập chính lấy từ các kho có minh chứng môn học, PR đã merge, một commit, liên kết được người mở, HEAD ổn định và phân tích được. [Quy trình sàng lọc](../c4-students-20261215/validate.py). Các PR đầu được tìm trong lịch sử của người có PR tiếp theo nên có thiên lệch chọn mẫu. Chưa chắc là lần đầu người đó lập trình hay lần đầu họ dùng GitHub.
- [V1](PROTOCOL.md) là nhãn kỹ thuật tự động trên diff BASE → HEAD với curly, no-nested-ternary, object-shorthand. Nhãn xác định theo file và rule, không dựa vào điểm 4C. V1 và C3 có chung phạm vi cú pháp. V1 có thể bỏ qua trường hợp lỗi mới thay lỗi cũ trong cùng file. Không có hai người gán nhãn độc lập. Kết quả chỉ đo khả năng xếp hạng theo V1, không đo độ chính xác tuyệt đối của bộ phát hiện. Nếu đã có finding cụ thể, luôn cho xem trực tiếp.
- [Từng lần chia](calibration.csv) dựng lại histogram, tần suất dự phòng và cả ba mốc chỉ trên tập chuẩn tương ứng. Lần lượt giữ riêng từng kho trong 11 kho, dùng 10 kho khác làm chuẩn. Tập này có thể chứa PR về sau ở kho khác. Kiểm tra thời gian dùng 439 PR merge trước 2026-07-01T06:30:02Z, bỏ 1 PR bắc qua mốc, 189 PR mở từ mốc trở đi. Đây là [mốc từ vòng trước](../devcare-evidence-20261215/audit.json). Cập nhật lịch sử cá nhân chỉ khi có PR đã merge trước thời điểm mở. Bộ chuẩn chung giữ nguyên. Hai kho phụ dùng toàn bộ chuẩn 629 và mốc phát hành, chỉ kiểm tra khả năng chuyển kho hồi cứu.
- Mẫu thời gian thuộc mẫu chính. Không cộng số PR ở các lần chia. Mô hình đã được lựa chọn sau khi xem dữ liệu. Những con số này mang tính thăm dò. Cần nhóm mới chưa dùng để lựa chọn công thức để kiểm tra xác nhận.

## Khi chưa có lịch sử

Bộ chuẩn 629 có [k,n] lần lượt [1545,5717], [294,3952], [82,40466] cho ba rule, xem [ruleCounts](reference.json). Tần suất làm trơn là 1546/5719, 295/3954 và 83/40468. Đây là số đếm vị trí đã gộp, có thể chịu ảnh hưởng của PR rất lớn. Không dùng các số này để tái hiện lần loại một kho. [F21 #44](examples/F21-44.json) chẳng hạn có 0 PR trước, lấy tỷ lệ của các kho ngoài F21, m lần lượt 7, 8, 15, cho C4 = 0,71492646 và S = 0,609074.

So sánh bằng sai số bình phương trung bình của tín hiệu từng vị trí. Với một PR, lấy tổng theo rule của z(1−q)² + (m−z)q² rồi chia tổng m. Sau đó trung bình đều từng PR có m > 0. z chỉ dùng lúc đánh giá. Giá trị nhỏ hơn tốt hơn. [Bảng kiểm tra](cold.csv) còn có trung bình theo vị trí để thấy ảnh hưởng quy mô.

| Thử nghiệm | PR có vị trí / tổng | Mặc định 0,5 | Chuẩn theo rule | Ưu tiên người khác trong kho rồi dùng chuẩn |
|---|---:|---:|---:|---:|
| PR đầu quan sát được | 32/35 | 0,25000 | 0,06921 | 0,06489 |
| Che lịch sử tác giả trên mẫu chính | 549/629 | 0,25000 | 0,04195 | 0,04403 |
| Che lịch sử theo lát cắt thời gian | 168/189 | 0,25000 | 0,04804 | 0,05238 |

Ưu tiên người khác trong kho có sai số thấp nhất trên mẫu đầu nhỏ. Chọn chuẩn theo rule vì tốt hơn 0,5 trong cả ba phép kiểm tra, kết quả tốt khi che lịch sử và dùng được ngay khi cả kho mới. Đây là lựa chọn vận hành có bằng chứng, chưa xác lập phương án tối ưu. Không dùng riêng cải thiện sai số vị trí để khẳng định hiệu quả xếp hạng PR. Chỉ 15/629 PR chính có rule hiện diện nhưng thiếu lịch sử của rule đó. Sau đổi dự phòng, AP chuyển từ 0,90717 sang 0,90824, số lượt trúng trong nhóm 10% vẫn là 63/69.

## Giá trị xếp hạng và mức ưu tiên

[Chi tiết từng PR](evaluations.csv) · [Bảng mô hình](ranking.csv) · [Từng kho](by-repo.csv) · [Khoảng bất định](intervals.csv) · [Mức ưu tiên](levels.csv)

- AP trong kho là trung bình precision tại điểm của mỗi PR dương, nhóm hòa điểm dùng cùng ngưỡng. Macro AP trung bình đều trên các kho có đủ hai lớp. no4 dùng ba đóng góp đầu, original dùng C4 với dự phòng 0,5, referenceOnly dùng chuẩn cho mọi rule kể cả khi có lịch sử và score là công thức bàn giao.
- Ngân sách lấy ceil(0,1 × số PR) riêng từng kho. Phá hòa theo thời điểm mở sớm hơn rồi số PR nhỏ hơn. Trên mẫu chính, precision ở ngân sách này là 63/69 và recall là 63/269. Nhóm CRITICAL gồm tất cả PR đạt ngưỡng, nên có thể khác danh sách lấy theo số lượt.
- Với 11 kho, macro AP 0,90824, khoảng phân vị bootstrap 95% [0,84512, 0,96150]. Chênh với bỏ C4 là +0,01501 [0,00828, 0,02198]. Chênh với dùng chuẩn thay mọi lịch sử là +0,00754 [0,00122, 0,01647].
- Theo thời gian, 6 kho đủ hai lớp, AP 0,85693. Chênh với bỏ C4 là +0,00602 [−0,00099, 0,01515] và với chỉ dùng chuẩn là −0,00366 [−0,02753, 0,01612]. Hai khoảng chứa 0. Chưa xác nhận lợi ích riêng ổn định. F10 và F31 có 25/105 dương, cả 4C và bỏ C4 đều trúng 6/12 lượt.
- [Mã tái lập](research.py) lấy lại mẫu kho có hoàn lại theo cặp, số kho mỗi lần bằng số kho đủ hai lớp. 20.000 lần, seed 20261215 để tái lập, lấy phân vị 2,5% và 97,5% của các trung bình. Giữ cố định các điểm đã chấm, không hiệu chỉnh chọn mô hình. Ít kho và các bộ chuẩn giao nhau nên không suy rộng thành bảo đảm vận hành.
- Theo thời gian, V1 dương lần lượt 17/94, 34/52, 18/20, 21/23 ở LOW → CRITICAL. Dùng mốc của 439 PR đầu là 0,490068, 0,777000 và 0,886418. Kết quả kiểm tra quy trình đặt ngưỡng. Ba mốc phát hành cố định được thử hồi cứu ở hai kho phụ, chỉ có 6 PR HIGH hoặc CRITICAL, 5 dương. Không quảng bá 39/43 là kết quả của ba mốc phát hành trên dự án mới.

## Tái lập

Trong thư mục giải nén, chạy Python 3.12 và Node. Bước đầu chỉ dùng thư viện chuẩn và dữ liệu đi kèm. Lệnh cuối tùy chọn cần TypeScript 5.9.3 tại workspace hoặc cài sẵn cục bộ.

~~~text
python -B research.py
node verify.cjs
node validate-types.cjs
~~~

[research.py](research.py) đối chiếu 923 điểm cũ trên các lần chia với [baseline.csv](baseline.csv) trước khi báo kết quả mới. [verify.cjs](verify.cjs) tính lại độc lập bằng JavaScript trên 112 dòng của hai kho phụ gồm 105 có lịch sử và 7 chưa có, hai ví dụ thật, các biên và đầu vào lỗi. [validate-types.cjs](validate-types.cjs) kiểm tra cấu trúc 6 JSON. Đây là kiểm tra triển khai phép tính, không tạo thêm nhãn độc lập. Muốn dựng lại đầu vào từ hồ sơ gốc, chạy python -B extract.py trước trong workspace có đủ các thư mục nghiên cứu cùng cấp. Repo nghiên cứu chứa dữ liệu đã trích. Các bản clone Git nguồn được giữ ngoài repo.

