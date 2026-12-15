# DevCARE-SE · Vì sao cộng C4 vào điểm ưu tiên review?

[Mở minh họa có thể chuyển từng PR](4C.html) · [Tổng hợp](summary.csv) · [Từng kho](by-repo.csv) · [Từng PR](pr.csv) · [Các PR ra/vào nhóm 10%](top10-changes.csv)

## Lời trả lời trước hội đồng

> Thưa hội đồng, nhóm tách hai câu hỏi. Việc truy xuất lịch sử cho thấy hệ thống có thể cung cấp dẫn chứng cho reviewer. Để quyết định có cộng C4 vào điểm hay không, nhóm giữ nguyên từng PR, nhãn đánh giá, C1 đến C3 và thứ tự phá hòa, sau đó đo lại thứ hạng khi bỏ phần đóng góp của C4.
>
> Trên 629 PR của 11 kho, khi thêm C4, Average Precision trung bình theo kho tăng từ 0,8932 lên 0,9072. Mười kho tăng, một kho giữ nguyên. Nếu chỉ review khoảng 10% mỗi kho, số PR có mức tăng vi phạm tìm được tăng từ 62 lên 63 trong 69 lượt. Vì vậy, lý do chính để giữ C4 là chất lượng thứ tự trên toàn danh sách của mẫu chính. Cải thiện ở đầu danh sách còn nhỏ.
>
> Chúng em cũng thay lịch sử tác giả bằng lịch sử kho. Điểm AP còn 0,9022. Kết quả cho thấy một phần lợi ích đến từ cấu trúc code và lịch sử chung. Lợi ích riêng của tác giả chưa nhất quán trong các kiểm tra khác. Nhóm giữ 4C làm chính sách ưu tiên có thể kiểm tra, không khẳng định 0,26 là trọng số tối ưu hay điểm số dự báo xác suất có lỗi.

## Nếu hội đồng hỏi sâu

### 1. Vì sao phải đưa C4 vào phép cộng khi đã hiển thị lịch sử?

Nếu mục tiêu chỉ là xem lại lịch sử thì không cần cộng C4. Khi mục tiêu là dùng ngữ cảnh lập trình viên để điều chỉnh **PR nào được xem trước**, ngữ cảnh phải có tác động vào quyết định xếp hạng. Cách cộng của nhóm làm cho tác động này đo được.

S = 0,32 C1 + 0,24 C2 + 0,18 C3 + 0,26 C4.

C1 đo quy mô thay đổi, C2 đo điểm rẽ nhánh trên dòng thêm, C3 đo số vị trí có thể kiểm tra. C4 dùng mức xuất hiện từng loại cấu trúc trong PR và tần suất lịch sử tương ứng của người mở. Điểm tăng thêm bị giới hạn trong khoảng 0 đến 0,26. Nếu hai PR hơn kém nhau trên 0,26 ở phần 3C, C4 không thể đảo thứ tự của cặp đó. Nếu C4 tăng 0,10 và các đầu vào khác giữ nguyên, tổng tăng 0,026 trước làm tròn.

Chọn cộng tuyến tính nghĩa là nhóm chấp nhận các thành phần có thể bù cho nhau khi xếp thứ tự. Dễ truy nguyên mức đóng góp là lý do thiết kế. Tính hữu ích phải kiểm tra bằng dữ liệu. [OECD và JRC, Handbook on Constructing Composite Indicators](https://www.oecd.org/content/dam/oecd/en/publications/reports/2008/08/handbook-on-constructing-composite-indicators-methodology-and-user-guide_g1gh9301/9789264043466-en.pdf) trình bày việc cân nhắc trọng số, tương quan, khả năng bù trừ và kiểm tra độ nhạy. Tài liệu này không xác nhận riêng mô hình DevCARE-SE.

### 2. Cho ví dụ C4 có thể làm thay đổi một quyết định cụ thể

Chọn F09 trong [bản minh họa](4C.html). Kho này lấy 11 trong 108 PR. So sánh thứ hạng, không so mức điểm tuyệt đối giữa 3C và 4C vì tổng trọng số của hai bên khác nhau.

| PR | Đóng góp C1–C3 | Phần cộng 0,26 C4 | Tổng 4C | Hạng khi bỏ C4 | Hạng khi giữ C4 | Nhãn V1 |
|---|---:|---:|---:|---:|---:|---|
| #199 | 0,541305 | 0,177175 | 0,718481 | 16 | 10 | Dương |
| #231 | 0,562035 | 0,089633 | 0,651667 | 9 | 22 | Âm |

#199 thua khoảng 0,02073 điểm ở phần 3C. Chênh phần cộng C4 khoảng 0,08754 đủ để đảo thứ tự. Nếu dùng lịch sử cả kho, #199 chỉ đứng thứ 13. Tại #199, [bằng chứng V1](../c4-reference-20261215/anchors.csv) ghi nhận object-shorthand tăng từ 0 lên 2 trong DraftService.js ở dòng 35 và 62. Điểm tổng dùng các thành phần chưa làm tròn. Hai PR là ví dụ xếp lại trên toàn kỳ, không khẳng định chúng cùng mở một lúc.

**Ví dụ ngược.** Ở kho phụ F10, #58 dương từ hạng 6 xuống hạng 8, #50 âm từ hạng 10 lên hạng 6. Ngân sách là 7 lượt. Hai ví dụ được chọn sau khi biết kết quả. Chúng giải thích cơ chế, còn kết luận dựa trên toàn bộ mẫu.

### 3. C4 có đếm lại C3 hay không?

C3 dùng tổng số vị trí. C4 dùng từng số lượng m theo rule, nhân tần suất q = (k + 1)/(n + 2) của lịch sử cùng tài khoản, cùng kho, đã merge trước khi mở PR. k là số vị trí dương theo V1 trong n vị trí có thể kiểm tra trước đó. L = tổng m × q, C4 = L/(1 + L). Hai chỉ số có chia sẻ thông tin quy mô. C4 còn xét cơ cấu rule và lịch sử. Không coi chúng là độc lập.

- [Kiểm tra cùng số vị trí](pair-summary.csv) có 85 cặp khác nhãn, cùng kho và cùng tổng số vị trí, từ 107 PR của 7 kho. 3C xếp PR dương trước ở 56 cặp, 4C ở 64 cặp. Trong đó 13 cặp được sửa đúng và 5 cặp bị đảo sai. Dùng lịch sử kho đạt 62 cặp. Các cặp dùng lại PR nên chỉ dùng mô tả.
- Khi giữ giống cả số lượng từng loại cấu trúc, chỉ còn 7 cặp, 3C đúng 4 và 4C đúng 3. Không có cặp khác nhãn trùng cả ba giá trị C1–C3 trong cùng kho. Vì vậy, không lấy đối chiếu này để kết luận lịch sử tác giả có tác động nhân quả.
- [Đối chứng trên chính từng PR](../devcare-c4-context-20261215/ratio-deltas.csv) thay hồ sơ tác giả bằng hồ sơ kho, giữ cấu trúc hiện tại như cũ, giúp đo phần lợi ích riêng của cá nhân hóa. AP giảm từ 0,9072 còn 0,9022. Cả ba lượt dương tăng thêm ở ngân sách 10% khi so với hồ sơ kho đều do F09. Bỏ F09, hai bên cùng 54/58. Xem [kiểm tra bỏ từng kho](../devcare-c4-context-20261215/omit.csv).

### 4. Vì sao 0,26? Bài báo gốc có kết luận khác không?

[Hồ sơ trọng số công bố](D:/Year2026/Summer2026/Paper/crawlDataset/camera-ready-artifact/results/expert_mean_weights.json) và [bản thảo](D:/Year2026/Summer2026/Paper/crawlDataset/DevCarePaper/main.tex#L118) ghi nhận năm chuyên gia, mỗi người phân bổ 100 điểm cho bốn chỉ số. Trung bình chuẩn hóa lần lượt là 0,32, 0,24, 0,18 và 0,26. Mức đồng thuận Kendall W = 0,321, p = 0,186. Không gọi đây là đồng thuận mạnh.

C4 nguyên thủy đo độ thiếu quen thuộc với file. [Kết luận RQ2 của bài gốc](D:/Year2026/Summer2026/Paper/crawlDataset/DevCarePaper/main.tex#L299) chưa xác lập lợi ích dự báo ổn định. Bản nghiên cứu hiện tại đo ngữ cảnh lịch sử vi phạm tại các loại vị trí cụ thể. Nhãn đánh giá cũng chuyển từ hoạt động sửa đổi sau đó sang tăng vi phạm quy ước. Nhóm kế thừa trọng số để giữ chính sách ban đầu và không tìm hệ số đẹp nhất trên mẫu đang chấm. Không được nói chuyên gia đã thẩm định định nghĩa mới. Thí nghiệm trả lời “chính sách hiện tại có ích trên mẫu nào?”, chưa trả lời “vì sao 0,26 tốt hơn mọi con số khác?”.

### 5. Nếu kết quả không ổn định thì tại sao vẫn giữ?

| Mẫu | AP bỏ C4 | AP với lịch sử kho | AP đầy đủ | Dương / lượt 10% khi bỏ C4 → đầy đủ |
|---|---:|---:|---:|---|
| 629 PR chính | 0,8932 | 0,9022 | **0,9072** | 62/69 → 63/69 |
| 189 PR sau mốc thời gian chung | 0,8509 | 0,8610 | **0,8569** | 19/23 → 19/23 |
| 105 PR hai kho phụ | 0,5852 | 0,5770 | **0,5740** | 6/12 → 5/12 |

Trên mẫu chính, chênh AP khi thêm C4 là +0,01395, khoảng phân vị bootstrap theo cặp 95% [+0,00782, +0,02048]. Khi lần lượt bỏ từng kho khỏi thống kê trên các điểm đã tính, mức tăng còn từ +0,01190 đến +0,01534. Với 20% mỗi kho, cả 3C và 4C cùng đạt 114/132. Nếu hội đồng chỉ quan tâm số trúng trong nhóm đầu thì mức cải thiện nhỏ và phụ thuộc ngân sách.

Ở lát cắt thời gian chung, chênh AP so với bỏ C4 là +0,00602 [−0,00133, +0,01560]. Dùng lịch sử kho lại cao hơn dùng tác giả. Hai kho phụ có bằng chứng môn học gián tiếp, chỉ báo mô tả. Tập thời gian thuộc 629 PR chính. Không cộng cỡ mẫu. Bằng chứng đủ để giữ một phương án thiết kế có kết quả thăm dò tích cực trên mẫu chính. Chưa đủ để tuyên bố mọi dự án đều cần C4.

## Kiểm tra số liệu

- [Đặc tả V1](../c4-reference-20261215/PROTOCOL.md) chỉ ghi dương khi số vi phạm tăng trong cùng file và rule, với vị trí bắt đầu trên dòng thêm. Ba rule gồm curly, no-nested-ternary và object-shorthand. V1 là nhãn tự động cấu trúc, không phải xác suất có bug. C4 không dùng nhãn hiện tại khi tính điểm.
- AP trong kho là trung bình precision tại ngưỡng của mỗi PR dương, các giá trị bằng nhau dùng chung ngưỡng. Trung bình AP cho mỗi kho đủ hai lớp cùng trọng số. AP 0,9072 không phải accuracy 90,72%. Ngân sách làm tròn lên trong từng kho, hòa điểm ưu tiên mở sớm rồi số PR nhỏ. Chỉ so xếp hạng. Bỏ 0,26 C4 khỏi tổng 4C giữ nguyên đóng góp C1–C3. Chia tổng còn lại cho 0,74 sẽ không đổi thứ tự trước làm tròn.
- [Mã kiểm tra](audit.py) xác minh SHA-256 của vòng trước, tính lại 923 dòng theo từng tập, đối chiếu cả ba cách tính với điểm đã khóa, và kiểm tra lại AP cùng số trúng ở hai ngân sách. [Tổng hợp kiểm tra](checks.json) · [Các cặp](pairs.csv) · [Chênh lệch gốc](../devcare-c4-context-20261215/ratio-deltas.csv).
- Phân vị C1–C3 của mẫu chính lấy từ các kho khác, có thể gồm PR về sau. Khoảng bootstrap từ [20.000 lượt theo kho](../devcare-c4-context-20261215/swap.py), giữ điểm cố định. Công thức C4 được chọn sau khi khảo sát chính dữ liệu này. Các khoảng mang tính thăm dò và chưa hiệu chỉnh chọn mô hình. Không suy diễn hiệu quả trên người, quan hệ nhân quả hay thời gian review.
- Bản thử nghiên cứu không thay đổi core. Để tái lập từ thư mục này, chạy python -B audit.py, python -B demo.py rồi node test.cjs với các thư mục đầu vào và jsdom của FE. Phiếu chỉ dùng nội bộ.
