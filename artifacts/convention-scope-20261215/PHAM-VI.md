# Phạm vi đề xuất cho DevCARE-SE

Kiểm tra ngày 15/12/2026. Mốc đối chiếu là [Staging ac0f6cd1](https://github.com/VinhTimoon/DevCare-BE/commit/ac0f6cd183b8e5b2fdf6c6f6a36e584c12c4ac56). Đề xuất này chưa thay đổi core hay policy.

## Tuyên bố có thể bảo vệ

DevCARE-SE hỗ trợ giảng viên ưu tiên review các PR JavaScript và TypeScript của sinh viên. Hệ thống đối chiếu BASE và HEAD để chỉ ra vi phạm mới thuộc danh mục quy tắc lập trình đã công bố, đồng thời cung cấp lịch sử chỉnh sửa file của tác giả. Kết quả không xác nhận chức năng nghiệp vụ, không chấm năng lực sinh viên và chưa cho biết xác suất PR có lỗi.

## Danh mục kiểm tra

Giữ nguyên các điều kiện hiện có trong [chính sách ưu tiên review](https://github.com/VinhTimoon/DevCare-BE/blob/ac0f6cd183b8e5b2fdf6c6f6a36e584c12c4ac56/config/review-priority-policy.json). Dùng nhóm chung để so sánh xuyên dự án. Báo cáo riêng hai nhóm cần điều kiện bổ sung. Khi đủ bằng chứng, mức review tối thiểu là MEDIUM. Không cộng thêm điểm vào 4C.

| Mã | Rule | Tình huống cần reviewer kiểm tra |
|---|---|---|
| CONV-001 | array-callback-return | Callback trong phương thức mảng cần trả về giá trị nhưng có đường chạy thiếu return |
| CONV-002 | no-unreachable | Code không thể chạy sau lệnh chuyển luồng |
| CONV-003 | no-unsafe-finally | Lệnh trong finally có thể ghi đè kết quả điều khiển trước đó |
| CONV-004 | no-unsafe-optional-chaining | Dùng kết quả optional chaining ở vị trí không chấp nhận undefined |
| CONV-005 | no-constant-binary-expression | Biểu thức so sánh hoặc logic có kết quả đã cố định |
| CONV-006 | no-dupe-else-if | Nhánh else-if trùng điều kiện |
| CONV-007 | valid-typeof | So sánh typeof với giá trị không hợp lệ |
| CONV-008 | use-isnan | Kiểm tra NaN bằng phép so sánh không phù hợp |
| CONV-009 | constructor-super | Gọi super không đúng trong constructor |
| CONV-010 | no-this-before-super | Dùng this hoặc super trước khi gọi super() |
| CONV-011 | no-async-promise-executor | Dùng hàm async làm executor cho Promise |
| CONV-012 | react-hooks/rules-of-hooks | Vi phạm quy tắc gọi Hook, có xác minh import được hỗ trợ và vị trí hàm, ngoài file test |
| ASYNC-001 | @typescript-eslint/no-misused-promises | Dùng Promise mới làm điều kiện, chứng minh được từ kiểu cục bộ |
| ASYNC-002 | @typescript-eslint/no-floating-promises | Bỏ await trên lời gọi đã đối chiếu ở cùng phạm vi hàm, có bằng chứng kiểu cục bộ |

Hai kiểm tra Promise loại file test khi nâng ưu tiên, cần dòng thay đổi và dữ liệu đủ đối chiếu. ASYNC-002 áp dụng cho file sửa đổi. Không tuyên bố phát hiện mọi Promise bị bỏ quên. Quy tắc React cần ngữ cảnh phù hợp. [Bộ phân loại ESLint](https://github.com/VinhTimoon/DevCare-BE/blob/ac0f6cd183b8e5b2fdf6c6f6a36e584c12c4ac56/src/modules/analysis/analyzers/eslint-review-policy.ts) và [bộ kiểm tra Promise](https://github.com/VinhTimoon/DevCare-BE/blob/ac0f6cd183b8e5b2fdf6c6f6a36e584c12c4ac56/src/worker-runtime/typed-promises-engine.ts) quy định các điều kiện này.

## Cách đánh giá

- Thu thập PR ở phiên bản đầu đủ điều kiện review. Ghi file, dòng, rule ID, phiên bản công cụ, BASE/HEAD, trạng thái quét và bằng chứng xác nhận lỗi mới. Phân biệt vi phạm do thay đổi gián tiếp với vi phạm ngay trên dòng thêm.
- Phạm vi ESLint gồm .js, .jsx, .mjs, .cjs, .ts và .tsx. Tôn trọng [bộ lọc đường dẫn của worker](https://github.com/VinhTimoon/DevCare-BE/blob/ac0f6cd183b8e5b2fdf6c6f6a36e584c12c4ac56/src/modules/analysis/analyzers/eslint-static-analyzer.service.ts). Báo riêng code ứng dụng và test. Tệp sinh tự động, thư viện vendor, tệp không đọc được hoặc thiếu ngữ cảnh không tạo bằng chứng âm.
- Chỉ gán dương khi người đối soát độc lập xác nhận ít nhất một vi phạm mới trong nhóm đang đo. Gán âm khi đã kiểm tra đủ các rule áp dụng trên toàn phạm vi liên quan và xác nhận không có vi phạm mới. Thiếu dữ liệu ghi UNKNOWN. Nhóm không áp dụng ghi N/A. Không xem việc CI xanh chung hay không có bình luận là bằng chứng âm.
- Đánh giá detector bằng precision và recall theo từng rule, số dương/âm và độ bao phủ. Đánh giá xếp hạng ở cấp PR bằng Precision@K và Recall@K so với FIFO với cùng ngân sách. Kiểm tra giá trị bổ sung của C4 bằng cách so sánh 3C và 3C + C4 với cùng policy. Không sử dụng đầu ra DevCARE để tự tạo đáp án.
- [C3 hiện tại](https://github.com/VinhTimoon/DevCare-BE/blob/ac0f6cd183b8e5b2fdf6c6f6a36e584c12c4ac56/src/modules/internal-workers/execution/worker-analysis-projector.ts#L390-L414) đếm finding mới từ SonarQube. Ghi nhãn riêng cho chỉ số này. SECRET-001 là tín hiệu bảo mật. Các cảnh báo style, biến không dùng, explicit any và exhaustive-deps không tự nâng priority theo danh mục này.

## Giới hạn minh chứng

[Script thử](check.cjs) và [kết quả](check.json) dùng mẫu tạo riêng để so sánh lỗi mới, lỗi cũ và trường hợp đã sửa. Đã gọi bộ so sánh ESLint và hàm quyết định ưu tiên với dữ liệu mẫu, kiểm tra riêng bộ xác minh Promise. Chưa kiểm tra toàn tuyến lưu trữ và giao diện trên server. Với .cjs không thử import React. Mã nguồn các hàm đã thử trùng Staging. Phiên bản typescript-eslint cài trên máy là 8.72.1, lockfile Staging là 8.74.0. Cần tái kiểm trên bản triển khai trước khi công bố chỉ số chất lượng.

[Thử nghiệm CI cũ](../c4-eligibility-20261215/BAO-CAO.md) sử dụng cấu hình của chính kho DevCare-BE. Không có rule ID nào trong năm loại lỗi khớp dòng thêm ở đợt đó trùng trực tiếp với danh mục trên. Cần tập kiểm định độc lập phù hợp trước khi khẳng định độ chính xác hoặc lợi ích của C4.
