# DevCARE-SE · Dữ liệu PR từ các nhóm sinh viên độc lập

Ngày 15/12/2026. **Đủ dữ liệu để tổ chức gán nhãn và thử nghiệm hồi cứu C4. Chưa có ground truth độc lập để công bố độ chính xác hoặc chọn công thức thắng.** Không sửa core, BE hay FE.

## Dữ liệu được chọn

[Danh sách kho và liên kết README ghim theo SHA](cohorts.csv) · [Tổng hợp theo tiêu chí lọc](summary.json) · [629 PR chính](strict.csv) · [Kiểm tra lại lịch sử](verification.json).

- Từ tìm kiếm GitHub công khai, xét kho JS/TS không phải fork có từ 45 PR merge và diskUsage tối đa 10.500 KB trong hai tập kết quả FPT đầu tiên. Các ngưỡng là lựa chọn lấy mẫu thuận tiện để xử lý dữ liệu, không phải quy chuẩn thống kê. Trong 14 kho, F10 và F31 chỉ có dấu hiệu môn học gián tiếp nên chỉ dùng khi kiểm tra bổ sung. 12 kho nêu rõ đồ án môn SWP391 hoặc WDP301 tại FPT University trong README. Đây là thông tin do nhóm dự án công bố. Không kiểm chứng danh tính hoặc tình trạng học của từng tài khoản.
- Không thấy ID GitHub của người mở PR đã merge trùng giữa các kho hay với người mở PR BE/FE DevCARE trong tập đối chiếu. Không thể loại trừ tài khoản phụ. Cùng trường và có thể cùng đề bài, nên vẫn cần đánh giá theo nhóm.
- Trong 12 kho chính có 2.011 PR, 1.896 PR đã merge do tài khoản User mở, 1.872 cặp commit dựng lại được, 1.450 PR có tệp trong phạm vi và 1.390 PR đủ dữ liệu để sàng lọc bằng hai cách. Sau lọc lịch sử và vai trò tác giả có 1.159 PR để chạy mô phỏng rộng. [Sổ sàng lọc](sample.csv) còn lưu cả hai kho đối chiếu, không cộng các tập con này lại.
- Tập chính thận trọng hơn chỉ giữ PR có một commit, HEAD là con trực tiếp của merge-base, commit không muộn hơn thời điểm mở PR, tác giả commit khớp tài khoản mở, không ghi nhận sự kiện đổi base, force push, chuyển draft hoặc sẵn sàng review trong phần timeline đã đọc. Không có bằng chứng tuyệt đối về SHA tại giây bắt đầu review. Cả lịch sử dùng cho D cũng qua điều kiện một commit. Không dùng lại HEAD đã tính.
- Còn **629 PR có 629 HEAD khác nhau, 35 tài khoản và 11 kho**. Chữ ký Git của các thay đổi JS/TS cũng khác nhau. Có 269 PR mang tín hiệu và 360 PR không có tín hiệu. Cả 11 kho đều có cả hai loại, 29 trong 35 tài khoản có cả hai loại. Trong số 629 PR, curly xuất hiện ở 230 PR, no-nested-ternary ở 98 và object-shorthand ở 39. Các rule có thể cùng xuất hiện. Xem mục single trong [summary.json](summary.json). Chỉ xét PR đã merge và chủ yếu một commit nên không suy rộng cho mọi PR.

## Bằng chứng, giả định và giới hạn

Hai cách kiểm tra là ESLint và mã riêng duyệt cây cú pháp Babel. Dùng curly ở chế độ all, no-nested-ternary và object-shorthand ở chế độ properties. Sàng lọc khi số cảnh báo của rule tăng trong cùng file và có cảnh báo tại dòng thêm. Cần đồng thuận theo rule, đường dẫn và dòng, không có file bỏ qua hay lỗi phân tích liên quan. Không thực thi mã sinh viên. Cách này có thể bỏ sót lỗi mới thay thế một lỗi cũ hoặc nhầm mã di chuyển. Quy ước do nghiên cứu đề xuất có thể khác chính sách cũ của từng nhóm. Không có tín hiệu chưa xác nhận toàn PR sạch.

Đã kiểm tra tên check, dấu mốc review và sàng lọc văn bản trao đổi, mở rộng thêm các luồng bị cắt và chú thích CI truy xuất được. Không tìm thấy bộ nhãn có sẵn xác nhận cả hai lớp theo đúng phạm vi. Tìm theo tên rule có thể bỏ sót nhận xét bằng ngôn ngữ tự nhiên. Dữ liệu lưu trong data/*-signals-*.json và data/*-expanded.json. Không chấp nhận CI xanh chung, không có bình luận hoặc đồng thuận hai bộ phân tích làm đáp án chuẩn.

Với mỗi file cũ, t là số commit của người mở PR, n là tổng số commit không phải merge trên file ở BASE, w là số dòng thêm cộng xóa, tối thiểu 1. Loại nếu lịch sử thiếu tác giả, không có file cũ hợp lệ hoặc có commit liên quan không sớm hơn khi mở PR. Không lần theo đổi tên sâu trong lịch sử. A là trung bình có trọng số w của 1/(1+t). B là 1 trừ trung bình t/n. C là số PR đã mở trước đó của cùng người trong kho. D_single là tỷ lệ có tín hiệu trên PR cùng người cùng kho đã merge trước lần mở hiện tại. Đã kiểm tra lại cả bốn trường cho từng PR và các liên kết lịch sử. D là mô phỏng hồi cứu, không thể coi nhãn gán hôm nay là có sẵn trong quá khứ.

## Bước đủ điều kiện bảo vệ

[Phiếu A](blind-A.csv) và [phiếu B](blind-B.csv) có cùng 701 hồ sơ, xáo thứ tự, không kèm dự đoán và điểm. Có 629 PR đánh giá và 72 PR chỉ dùng làm lịch sử. [Khóa ghép lịch sử](history-keys.json) dùng sau gán nhãn. Chưa gán nhãn thay người đánh giá.

Đề xuất cố định quy ước với giảng viên, giao hai người đọc độc lập từng diff và ngữ cảnh BASE/HEAD, ghi rule, dòng, phạm vi đã xem, kể cả PR không bị máy báo. Chỉ gán âm nếu đã kiểm tra đủ toàn bộ phạm vi, thiếu thông tin giữ UNKNOWN. Phân xử bất đồng và báo cáo độ đồng thuận trước phân xử. Tính lại D bằng nhãn đã xác nhận của PR trước. Nếu cần chứng minh vận hành theo thời gian thực, phải có thêm đợt lưu nhãn có dấu thời gian trước PR kế tiếp. Nếu yêu cầu dùng nhãn đã có sẵn từ lúc review thì đợt này chưa đáp ứng.

Giữ riêng các nhóm kiểm định, không chọn công thức và báo cáo hiệu quả trên cùng nhóm. So sánh 3C với 3C cộng từng C4 trên cùng các PR và ngân sách review, báo cáo Precision@K, Recall@K và độ bất định theo nhóm. Cỡ mẫu thực sự có ích phụ thuộc mức chênh lệch muốn phát hiện và sự phụ thuộc trong từng nhóm. Không coi 629 PR là 629 quan sát độc lập. Chưa có bằng chứng để khẳng định C4 cải thiện xếp hạng.

[Đọc dữ liệu](getdata.py) · [Dựng diff](scan.py) · [Kiểm tra cú pháp](student.cjs) · [Đối chiếu](assess.py) · [Kiểm tra tập chính](validate.py). Tất cả tệp thử nghiệm nằm ngoài core. Chỉ dùng tổng hợp khi trình bày công khai vì các mã băm vẫn có thể liên kết với PR.
