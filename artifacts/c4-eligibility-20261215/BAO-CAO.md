# Kiểm tra dữ liệu C4 của DevCARE-SE

Ngày 15/12/2026 · Kiểm kê lịch sử và thử khả năng đo · Không sửa core

**Không có PR nào trong 543 merge commit đạt đồng thời các điều kiện kiểm định 4C có nhãn độc lập.** Kết quả xác nhận là 0/543 trong nguồn đã kiểm tra. Đây là giới hạn dữ liệu. Không thể suy ra tỷ lệ vi phạm bằng 0 hay C4 vô dụng.

## 1. Phạm vi và bằng chứng

Một mẫu chính thức cần có tác giả xác định được, đúng cặp SHA lúc bắt đầu review, lịch sử trước thời điểm đó để đo cả A/B/C/D, và nhãn độc lập ở cấp PR cho cùng bộ quy tắc. D cần cả nhãn của PR trước, đã có trước lần đánh giá hiện tại. Không lấy việc đã merge, không thấy comment, hoặc CI xanh chung làm nhãn sạch. Không tạo cặp âm từ bản sửa sau đó.

[Danh sách 543 bản ghi](pr-audit.csv) · [Số liệu theo kho](repository-summary.csv) · [Git SHA của 7 bản sao](tips.json) · [Tính thử A/B/C tại lúc merge](offline-abc.csv)

| Kho | Merge | Khớp GitHub | Tài khoản User | Sửa file JS/TS có sẵn | Có PR trước cùng người | Đủ A/B/C ở lúc merge | Đủ cả bốn và nhãn chuẩn |
|---|---:|---:|---:|---:|---:|---:|---:|
| R01 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| R02 | 197 | 197 | 196 | 169 | 81 | 67 | 0 |
| R03 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| R04 | 101 | 101 | 49 | 9 | 2 | 6 | 0 |
| R05 | 27 | 27 | 17 | 13 | 4 | 11 | 0 |
| R06 | 82 | 82 | 54 | 46 | 34 | 34 | 0 |
| R07 | 133 | 130 | 93 | 76 | 68 | 10 | 0 |
| **Tổng** | **543** | **538** | **410** | **313** | **189** | **128** | **0** |

Các cột “có PR trước” và “đủ A/B/C” là hai phép lọc độc lập trong 313 mẫu. C có thể nhận giá trị 0. Giao của hai cột là 70 PR. Trong 313 PR có 138 PR từng có một PR khác thuộc cùng tập 313 đã merge trước lúc mở, do cùng tài khoản trong cùng kho. Trong 128 mẫu tính thử A/B/C có 53 PR thỏa điều kiện lịch sử hẹp này. Các PR trước vẫn thiếu nhãn đã kiểm chứng để tính D.

- Đối chiếu GitHub theo kho, số PR, SHA merge và SHA HEAD cuối. Hai bản ghi R03 lệch SHA merge và ba bản ghi R07 không tìm thấy theo số. Trong 538 bản ghi khớp có 127 bot, một tài khoản không còn xác định và 410 tài khoản User. User là loại tài khoản GitHub, chưa xác nhận người đó là sinh viên.
- Trong 410 có 317 PR còn file .js, .jsx, .ts hoặc .tsx trong diff cuối sau khi bỏ tệp bị xóa. Bốn PR chỉ thêm file thuộc nhóm này. Kiểm tra theo đuôi file, chưa áp bộ lọc production và generated của core.
- Chỉ 366/538 cặp BASE trên GitHub trùng parent thứ nhất. Hai parent của merge không tái hiện chắc chắn phiên bản đầu tiên sẵn sàng review. Cột review_head_proven đánh dấu việc chưa xác nhận đủ revision đầu trong hồ sơ kiểm kê.
- Đã kiểm tra trạng thái và tên check ở HEAD cuối, các workflow pull_request GitHub còn trả về, ghép theo số PR, SHA hoặc nhánh nguồn trong khoảng PR tồn tại. Chỉ 5 PR có Lint Check, đều của bot R06. Hai PR User R07 ghép được với workflow build, không có bước lint. Không khẳng định các workflow hoặc check cũ đã hết hạn chưa từng tồn tại.
- A/B thử ở thời điểm merge dùng commit không phải merge truy cập được từ parent thứ nhất, theo path trước thay đổi, đối chiếu ID tác giả GitHub. Giới hạn ở file có sẵn. Nếu thiếu ánh xạ tác giả cho bất kỳ commit liên quan nào hoặc thiếu lịch sử file thì không giữ A/B. Không theo dõi rename xuyên suốt lịch sử. Lấy người mở PR làm đơn vị khảo sát, chưa tách tác giả từng hunk. Git có báo nhiều merge-base ở một bản ghi, giữ merge-base đã ghi trong diffs.csv. Các phép tính phụ này không cấp nhãn chuẩn.

### Kiểm tra bổ sung ngoài CI

Qua hai lượt sàng lọc, đã kiểm tra 1.899 mục gồm bình luận, nhận xét review và nội dung trong luồng thảo luận trên 410 PR User. Trong đó 26 PR có từ khóa liên quan lint, 21 có ít nhất một mục gắn commit, 5 có cụm từ giống kết quả kiểm tra. Bốn trong 5 không có PR trước cùng tài khoản trong kho. PR còn lại không có chuỗi nhãn cùng bộ rule cho C4-D. Việc sàng lọc theo từ khóa có thể bỏ sót, nhất là trả lời nằm sâu trong luồng thảo luận. Không lấy một nhận xét rời rạc hoặc thiếu nhận xét làm nhãn toàn PR.

[Sổ nhãn đã xác minh](accepted-labels.csv) chỉ có tiêu đề vì không tìm được hồ sơ đủ bằng chứng. Cột review_head_proven ghi nhận có hay không chứng cứ revision trong sổ này. Kết quả không loại trừ khả năng bên quản lý kho còn giữ báo cáo độc lập ngoài GitHub.

## 2. Thử phương án thay thế bằng CI có sẵn của DevCare-BE

**Đây là một tập khác, không cộng vào 543.** Mục tiêu là thử khả năng thu thập một tín hiệu khách quan có trước từ CI. Nhãn thử chỉ phản ánh ESLint của dự án trên phiên bản CI đã quét. Không dùng làm ground truth đầy đủ cho coding convention hoặc so sánh độ chính xác của DevCARE.

[Đối chiếu 228 PR với CI](ci-trial.csv) · [128 PR dùng thử](pilot-128.csv) · [Dữ liệu tính lại theo file](trial-traces.json) · [So sánh và kiểm tra độ ổn định](pilot-ranks.csv)

- Từ 273 PR trên GitHub, lọc CI quality.yml cho pull_request từ 15/09/2026 và ghép duy nhất theo kho nguồn, nhánh, khoảng thời gian hoạt động. Lấy lần chạy đầu quan sát được sau mở hoặc ready, attempt đầu. Ghép được 228 PR, gồm một bot. Trong 227 User, lint thành công 198, thất bại 13 và bỏ qua 16.
- Trong 13 lần thất bại, 6 PR có 13 chẩn đoán ESLint khớp dòng thêm so với parent BASE của checkout CI, một PR có lỗi chưa khớp dòng thêm, bốn PR đã đi qua ESLint đến phần kiểm tra kiến trúc, hai PR thoát mã 134. Không dùng bảy ca chưa xác định là dương hoặc âm.
- Để kiểm tra sâu, lấy PR từ #50, CI bắt đầu trong vòng 60 giây kể từ mốc review ước tính. Đây là giới hạn của đợt thử, không phải ngưỡng khoa học. Đối chiếu số PR trong log checkout, SHA merge tạm, hai parent, HEAD của workflow và phân trang file. Trong 187 User trong cửa sổ này, 178 có bằng chứng chạy ESLint, 175 có cặp đã đối chiếu và danh sách file đủ, 153 đủ A/B trên file .ts có sẵn trong src/apps/libs/test. Bỏ các thay đổi cấu hình được nhận diện và các kết quả mơ hồ, còn 131 quan sát gồm 6 có lỗi khớp dòng thêm và 125 lint thành công. Bỏ lần đầu chưa có lịch sử CI đủ điều kiện của mỗi tài khoản còn 128 quan sát, gồm 5 có lỗi và 123 thành công. Cả 128 có SHA HEAD riêng.
- Không suy ra “không vi phạm toàn PR” từ lint thành công. Lệnh có thể cho phép cảnh báo, bỏ qua một số file hoặc dùng cấu hình khác giữa các kỳ. Sáu PR trên chỉ có bằng chứng tại dòng thêm trên cây merge tạm. Chưa xác nhận toàn bộ chênh lệch BASE/HEAD bằng cùng cấu hình. Không tuyên bố những lỗi này thuộc bộ quy tắc nâng priority hiện hành.
- Thử nghiệm dùng người mở PR. Các trường A/B trên file đã tồn tại dùng lịch sử Git không tính merge, chỉ tính theo đường dẫn tương ứng tại BASE. Với mỗi file, t là commit người mở PR đã tạo, n là tổng số commit trên file, w là max(1, số dòng thêm + xóa). A = tổng w/(1+t) chia tổng w. B = 1 − trung bình t/n. C là số PR khác trước mốc review của cùng tác giả trong kho. D_proxy là tỷ lệ có lỗi khớp dòng thêm trên các PR được giữ của cùng người có kết quả CI đã cập nhật trước mốc review. D_proxy dùng lịch sử quan sát được, không coi lần thiếu lịch sử là 0. Các phép tính này không phải kết quả của core production.
- Trong trial-traces.json, file_counts lần lượt là đường dẫn, t, n, w, số commit không ánh xạ được tác giả. history_prs chứa các PR dùng tính D_proxy. Cột ground_truth luôn UNKNOWN.

### Giá trị thực nghiệm

Đếm số PR có lỗi CI khớp trong nhóm đầu, lấy trần của ngân sách review. Xếp A, B và D_proxy cao trước, C thấp trước. Hòa thì ưu tiên mốc review sớm, sau đó đến số PR. FIFO dùng cùng mốc review. Đây là xếp hạng hồi cứu toàn tập, chưa mô phỏng hàng chờ của từng ngày.

| Phương pháp | Top 5% (7) | Top 10% (13) | Top 20% (26) |
|---|---:|---:|---:|
| FIFO | 0 | 1 | 1 |
| A – Lịch sử sửa file | 1 | 1 | 2 |
| B – Ownership | 1 | 2 | 2 |
| C – Số PR trước | 1 | 1 | 2 |
| D – Lịch sử lint quan sát được | 0 | 0 | 0 |

B tìm được #71 và #203 trong 13 PR đầu. Chỉ có ba tài khoản, phân bố 101, 20 và 7 PR. Khi loại lần lượt từng tài khoản rồi xếp lại, B, A và C đều bắt được một ca trong Top 10% của từng tập còn lại. Riêng 38 PR tháng 12 không có ca dương theo định nghĩa thử. Chưa có cơ sở chọn B, xác nhận C4 giúp ích khi thêm vào 3C, hoặc công bố hiệu quả trên sinh viên nói chung.

Ví dụ [PR #128](https://github.com/VinhTimoon/DevCare-BE/pull/128) có [sáu chẩn đoán ESLint trên dòng thêm](https://github.com/VinhTimoon/DevCare-BE/actions/runs/42338779427/job/128301599365). Trên tám file cũ xét trong thử nghiệm, tất cả commit lịch sử ánh xạ về người mở PR nên B = 0. Trường hợp này cho thấy ownership cao không bảo đảm PR sạch. Một ví dụ không đủ bác bỏ xu hướng thống kê.

Các lỗi trên dòng thêm liên quan đến 5 rule của typescript-eslint gồm no-unused-vars, no-unsafe-call, no-unsafe-assignment, no-unsafe-member-access và unbound-method. Không có rule ID nào trùng trực tiếp với [danh sách nâng priority](https://github.com/VinhTimoon/DevCare-BE/blob/f1b1845af8530a5430ff3b900bb286b235c122f9/config/review-priority-policy.json) ở commit f1b1845a. Vì vậy phép thử đo khả năng xếp hạng các tín hiệu ESLint của kho. Không dùng nó để kết luận về độ chính xác của policy đang triển khai.

## 3. Quyết định đề xuất

Giữ nguyên core và chưa chốt công thức. Dùng luồng lưu bằng chứng CI của kho sinh viên làm nguồn thực nghiệm cho đợt tiếp theo. Khóa trước danh mục rule, phạm vi file, phiên bản công cụ và cách nhận diện lỗi mới. Lưu riêng BASE và HEAD ở lần sẵn sàng review đầu tiên cùng báo cáo CI có rule, dòng, phạm vi kiểm tra và thời điểm hoàn thành. Không dùng đầu ra DevCARE tự tạo nhãn. Chỉ xác nhận âm khi có bằng chứng đã kiểm tra đủ phạm vi. Dùng lịch sử đã biết ở thời điểm đánh giá cho D. Thu thập trên nhiều nhóm, giữ riêng nhóm và thời gian chưa dùng để chọn công thức. Đối chiếu 3C với 3C + từng C4 trên cùng mẫu, cùng ngân sách và có khoảng bất định theo nhóm. Trước khi có đủ cả hai lớp trong tập giữ riêng, chỉ báo cáo khả năng thu thập dữ liệu.

## 4. Kiểm tra lại

Dùng Python trong thư mục này với bộ dữ liệu đã lưu và các checkout gốc. Chạy summary.py, trial.py, rồi ranks.py. Các bước này đọc Git tại máy và dữ liệu lưu trong data, chỉ ghi vào thư mục kiểm kê. Các bộ đếm ground_truth và eligible trong summary.py phản ánh kết luận đối soát của đợt này, không phải bộ phân loại tự động tổng quát. Không áp dụng nguyên trạng cho dữ liệu mới. Đối chiếu các trích xuất API với mã trong fetch.py, actions.py, pilot.py, evidence.py và check_pairs.py. Các tệp không chứa log CI nguyên văn. ID đã băm vẫn là dữ liệu có khả năng liên kết khi có số PR, nên chỉ dùng bảng tổng hợp khi trình bày công khai.
