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

## Cặp trùng giả lập (CRM-AI-02)
Hai bộ này không có thông tin liên hệ nên sẽ tự tạo khách giả.
- Cặp trùng: chép một khách rồi sửa nhẹ (viết hoa, bỏ dấu, đảo họ tên, đổi cách viết số).
- Cặp không trùng: hai khách khác nhau, có cả trường hợp cùng tên.
- Email dùng example.com, số điện thoại bắt đầu bằng 000.

## Consent (QT5)
- Chỉ đưa vào AI khách đã đồng ý.
- Lọc trước khi chạy AI.
- Hai bộ trên không có cột consent, khi demo sẽ gán giả.
- Chỉ đưa vào AI khách đã đồng ý.
- Lọc trước khi chạy AI.
- Hai bộ trên không có cột consent, khi demo sẽ gán giả.
