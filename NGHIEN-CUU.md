# Hành trình nghiên cứu DevCARE-SE

**Để triển khai, dùng [bản bàn giao 4C v1](artifacts/devcare-handoff-20261215/BAN-GIAO.md).** Những vòng trước ghi nhận câu hỏi và phương án ở thời điểm thử nghiệm. Đọc các kết luận theo trình tự để biết lý do đổi hướng.

| Bước | Tài liệu | Câu hỏi của vòng nghiên cứu |
|---|---|---|
| 01 | [Điều kiện dữ liệu ban đầu](artifacts/c4-eligibility-20261215/BAO-CAO.md) | Vì sao 543 merge commit không cung cấp đủ nhãn độc lập? |
| 02 | [Phạm vi quy ước](artifacts/convention-scope-20261215/PHAM-VI.md) | DevCARE kiểm tra được rule nào trên JS/TS? |
| 03 | [Kiểm tra 14 rule](artifacts/c4-14rules-20261215/KET-LUAN.md) | Có PR đủ cả bằng chứng, lịch sử và nhãn không? |
| 04 | [Mở rộng phạm vi](artifacts/c4-wider-20261215/KET-LUAN.md) | Có thể kiểm tra chéo những cấu trúc cú pháp nào? |
| 05 | [Kho sinh viên độc lập](artifacts/c4-students-20261215/KET-LUAN.md) | Chọn tập 701 PR ra sao? |
| 06 | [Nhãn tham chiếu V1](artifacts/c4-reference-20261215/KET-LUAN.md) | Một vi phạm tăng trong cùng file và rule được xác định như thế nào? |
| 07 | [Kiểm toán kỹ thuật](artifacts/c4-audit-113-20261215/KET-LUAN.md) | Chương trình kiểm tra độc lập có tái hiện được nhãn ở 113 PR không? |
| 08 | [Các công thức C4 ban đầu](artifacts/c4-experiment-20261215/KET-LUAN.md) | Vì sao chưa thể chọn một cách đo ngữ cảnh chỉ từ các thử nghiệm đầu? |
| 09 | [Nguồn ngưỡng và đối chứng](artifacts/devcare-evidence-20261215/KET-LUAN.md) | Các trần cũ có mất thông tin và ảnh hưởng tới thứ tự ra sao? |
| 10 | [Giữ phép cộng 4C](artifacts/devcare-four-20261215/KET-LUAN.md) | Có thể thay thước đo nội bộ từng thành phần không? |
| 11 | [Bão hòa và ngữ cảnh](artifacts/devcare-c4-context-20261215/KET-LUAN.md) | Dạng tích và L/(1+L) khác nhau thế nào? |
| 12 | [Hỗ trợ reviewer](artifacts/devcare-reviewer-20261215/KET-LUAN.md) | Truy lại bằng chứng từ PR trước có tái lập được không? |
| 13 | [Lập luận bảo vệ việc cộng C4](artifacts/devcare-defend-4c-20261215/BAO-VE-4C.md) | Khi bỏ C4, thứ tự thay đổi ra sao? |
| 14 | [Bản chốt và kiểm chứng cuối](artifacts/devcare-handoff-20261215/KIEM-CHUNG.md) | Khóa bộ chuẩn, xử lý tác giả mới, phân mức và bàn giao dữ liệu như thế nào? |

## Khi thấy nhiều số AP khác nhau

- [0,9025](artifacts/devcare-four-20261215/comparison.csv) thuộc phiên bản dùng dạng tích cho C4.
- [0,9072](artifacts/devcare-c4-context-20261215/KET-LUAN.md) thuộc phiên bản L/(1+L) còn dùng 0,5 khi thiếu quan sát của rule.
- [0,9082](artifacts/devcare-handoff-20261215/ranking.csv) thuộc bản chốt thay giá trị dự phòng bằng tần suất của từng rule trong bộ chuẩn. Xem dòng `repo, score`. Dòng `original` trong bảng này chỉ phiên bản 0,9072, không phải core BE cũ.

Các phiếu HTML trong những vòng trước là minh họa tại thời điểm thử nghiệm. Dùng [hai phiếu JSON thật của bản cuối](artifacts/devcare-handoff-20261215/examples/) khi thuyết trình. Các file có tiền tố `synthetic-` chỉ dùng thử hợp đồng.

## Phạm vi lưu trữ và tái lập

- Repo lưu các tài liệu, chương trình, biểu mẫu, dữ liệu đã trích và kết quả của đợt 15/12/2026. Loại bản clone Git nguồn, thư viện cài đặt, cache, nhật ký cài đặt và ZIP trùng nội dung. Không có mã sản phẩm BE/FE trong repo này.
- Để giữ nguyên dấu vân tay bằng chứng, các hồ sơ lịch sử giữ đường dẫn tương đối tới workspace hoặc đường dẫn ổ đĩa của tác giả. Các đường dẫn đó chỉ hoạt động ở môi trường gốc. Dùng [cấu hình lưu kèm](sources/risk-policy-before.json), [trọng số](artifacts/devcare-handoff-20261215/expert_mean_weights.json) và [đặc tả tích hợp có liên kết commit](artifacts/devcare-handoff-20261215/TICH-HOP.md) khi đọc trên GitHub. Hai tài liệu bàn giao đã được điều chỉnh liên kết và cập nhật mã băm tương ứng.
- Chạy `python -B verify.py` từ thư mục gốc để kiểm tra những tệp có tên trong các manifest được hỗ trợ và tái lập bản cuối. Công cụ thông báo riêng bốn đường dẫn mã BE ngoài repo trong [manifest vòng thử đầu](artifacts/c4-experiment-20261215/manifest.json). Hai cấu hình BE được kiểm tra bằng bản lưu kèm.
- Muốn chạy lại bước thu thập từ GitHub, phân tích AST trên mã gốc hay mở công cụ lịch sử cần môi trường, quyền truy cập và thư viện của từng vòng. Không có yêu cầu chạy các script thu thập để kiểm tra kết quả bản cuối. Kiểm tra kiểu JSON là bước tùy chọn với TypeScript 5.9.3 đã cài, chạy `node validate-types.cjs` trong thư mục bàn giao.
