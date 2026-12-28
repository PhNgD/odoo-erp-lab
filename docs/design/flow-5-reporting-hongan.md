# Thiết kế Flow 5 – Reporting & Analytics (`KAN-16`)

## 1. Yêu cầu chi tiết (Requirements)
- Hỗ trợ 3 loại báo cáo OOP kế thừa từ `BaseReportGenerator`:
  1. `PipelineFunnelReport`: thống kê tổng lead (`total_leads`), lead đã đóng (`total_closed`), lead mở (`open_count`), `won_count`, `lost_count`, `win_rate`, `loss_rate`, `conversion_rate`.
  2. `LostReasonReport`: thống kê lý do mất cơ hội, chuẩn hóa `.strip()`, gom các giá trị rỗng/`None`/`"   "` vào `"Chưa rõ lý do"`, sắp xếp ổn định giảm dần theo số lượng.
  3. `AICalibrationReport`: đối chiếu `ai_priority` dạng chuỗi (`"low" | "medium" | "high"`) từ Flow 3 với kết quả thực tế (`won`/`lost`), trả về `tp`, `fp`, `tn`, `fn`, `accuracy`, `precision`, `recall`.
- Phân quyền truy cập:
  - `salesperson`: chỉ được xem dữ liệu của chính mình (`requested_user_id` là `None` hoặc bằng `user_id`), không được bật `scope_all_team=True`.
  - `manager`: khi `scope_all_team=False` chỉ xem dữ liệu trong `team_id` của mình; khi lọc `requested_user_id` khác team sẽ trả về tập rỗng.
- Ràng buộc dữ liệu đầu vào (`ReportFilter`, `frozen=True`): không nhận `datetime` cho `date_from`/`date_to`, `date_from <= date_to`, các trường ID phải là `int > 0` (không nhận `bool`), `role` thuộc `UserRoleScope`.

## 2. Đặc tả Use Case (7 dòng)

| Hạng mục | Nội dung |
| :--- | :--- |
| **Mã / Tên UC** | UC-F5-01: Xem & Sinh báo cáo Pipeline, Lost Reason, AI Calibration |
| **Tác nhân (Actors)** | Salesperson, Sales Manager |
| **Tiền điều kiện** | Người dùng đã đăng nhập, có `user_id`, `role`, `team_id` hợp lệ |
| **Hậu điều kiện** | Trả về JSON kết quả báo cáo và lưu snapshot vào `D8 erp_report_snapshot` |
| **Luồng chính** | 1. Nhập `ReportFilter` → 2. Validate đầu vào → 3. Kiểm tra quyền → 4. Lọc bản ghi → 5. Tính chỉ số → 6. Trả kết quả |
| **Luồng ngoại lệ** | `date_from > date_to` (`ValueError`), sai kiểu `datetime`/`bool` (`TypeError`/`ValueError`), vượt quyền (`PermissionError`), tập rỗng (trả `0` / `[]`) |
| **Quy tắc nghiệp vụ** | Chỉ đọc `D1/D4/D5/D6`, chỉ ghi `D8`; `ai_priority` dùng chuỗi `"low" | "medium" | "high"` từ `PriorityTier` |

### Sơ đồ Use Case
```mermaid
flowchart LR
    SP[Salesperson] --> UC1((Xem báo cáo cá nhân))
    MG[Sales Manager] --> UC2((Xem báo cáo team / lọc user))
    UC1 --> UC3((Sinh Pipeline Funnel))
    UC1 --> UC4((Sinh Lost Reason))
    UC2 --> UC3
    UC2 --> UC4
    UC2 --> UC5((Sinh AI Calibration))