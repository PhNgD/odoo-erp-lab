# KAN-10: Nguồn dữ liệu cho AI trong CRM

Mình chọn 2 bộ. Bộ CRM có Won/Lost nên dùng chính, bộ Bank dùng thêm để thử chấm điểm lead.

## Dữ liệu

| | CRM Sales Opportunities | Bank Marketing |
|---|---|---|
| Link | https://mavenanalytics.io/data-playground/crm-sales-opportunities | https://archive.ics.uci.edu/dataset/222/bank+marketing |
| Giấy phép | Public Domain | CC BY 4.0 (phải ghi nguồn) |
| File chính | sales_pipeline.csv | bank-additional-full.csv |
| Số dòng × cột | 8.800 × 8 | 41.188 × 21 |
| Cột nhãn | deal_stage (Won 4.238, Lost 2.473) | y (yes 4.640, no 36.548) |
| SĐT/email | Không thấy | Không thấy |

Số liệu đếm trên bản sao ở GitHub (Akhfash451/b2b-sales-pipeline-analysis và selva86/datasets).

## Độ sạch
- Bộ CRM: thiếu account 1.425 dòng; close_date, close_value trống 2.089 dòng. Tên sản phẩm lúc ghi GTXPro lúc ghi GTX Pro, cần sửa trước khi ghép bảng.
- Bộ Bank: có giá trị "unknown" (nhiều nhất ở cột default), 12 dòng trùng. Không nên dùng cột duration vì gọi xong mới biết.
  
## Xử lý trước khi dùng
- Bộ CRM: chỉ dùng 6.711 dòng đã đóng (Won 4.238, Lost 2.473). Loại cột close_date và close_value khỏi đầu vào để chống leakage (lộ kết quả).
- Bộ Bank: xóa 12 dòng trùng trước khi chia tập train/test, bỏ cột duration.
- Bộ Bank lệch lớp (khoảng 11,27% yes): chia tập giữ nguyên tỷ lệ (stratify), dùng class weight nếu cần, đánh giá bằng precision, recall, F1, PR-AUC thay vì chỉ accuracy.
- Ghi công (CC BY 4.0): Moro, S., Rita, P., & Cortez, P. (2014). Bank Marketing [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306. Giấy phép https://creativecommons.org/licenses/by/4.0/. Nhóm có xử lý lại dữ liệu (xóa dòng trùng, bỏ cột duration).
  
## Cặp trùng giả lập (CRM-AI-02)
Hai bộ này không có thông tin liên hệ nên sẽ tự tạo khách giả.
- Cặp trùng: chép một khách rồi sửa nhẹ (viết hoa, bỏ dấu, đảo họ tên, đổi cách viết số).
- Cặp không trùng: hai khách khác nhau, có cả trường hợp cùng tên.
- Email dùng example.com, số điện thoại bắt đầu bằng 000.

Ca khó:
- Email dùng chung (ví dụ info@, sales@): trùng email chưa chắc là cùng một người.
- Đổi SĐT: cùng một người nhưng số mới khác số cũ, phải dựa thêm vào tên, email, công ty.
- Khác người cùng công ty hoặc công ty con: tên công ty, tên miền giống nhau nhưng không được gộp.

Lưu ý (QT1): số giả đầu 000 có thể bị regex SĐT từ chối, chỉ cho phép khi test.

## Consent (QT5)
- Chỉ đưa vào AI khách đã đồng ý.
- Lọc trước khi chạy AI.
- Hai bộ trên không có cột consent, khi demo sẽ gán giả.
