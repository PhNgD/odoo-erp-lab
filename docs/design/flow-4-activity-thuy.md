# Flow 4 (P4) – Phân công nhân viên và Activity quá hạn

## 1. Mục đích

Flow 4 được xây dựng để hỗ trợ quản lý việc phân công Lead cho nhân viên hoặc đội bán hàng. Khi một Lead được giao cho nhân viên, hệ thống cần tạo hoạt động nhắc việc đầu tiên để nhân viên biết mình cần liên hệ và chăm sóc khách hàng.

Ngoài việc phân công, hệ thống còn cần theo dõi thời hạn xử lý. Nếu hoạt động đã đến hạn nhưng nhân viên chưa hoàn thành thì hệ thống phải nhận diện và hiển thị cảnh báo quá hạn.

Mục tiêu của luồng này là giúp việc phân công rõ ràng hơn, hạn chế bỏ sót khách hàng và giúp quản lý theo dõi được tình hình xử lý công việc.

## 2. Phạm vi và yêu cầu chức năng

### 2.1. Phân công Lead

- Quản lý có thể chọn nhân viên hoặc đội bán hàng phù hợp để nhận Lead.
- Hệ thống kiểm tra danh sách nhân viên đủ điều kiện nhận việc theo quy tắc nhóm đã thống nhất.
- Hỗ trợ phương thức phân công xoay vòng (Round Robin).
- Hỗ trợ phương thức phân công theo mức độ ưu tiên (Priority Based).
- Khi không có nhân viên phù hợp, hệ thống phải thông báo và không tự ý gán Lead cho người không đủ điều kiện.
- Kết quả phân công cần được ghi nhận để có thể kiểm tra lại lịch sử.

### 2.2. Tạo hoạt động nhắc việc

- Sau khi phân công thành công, hệ thống tạo hoạt động chăm sóc đầu tiên trên Lead.
- Hoạt động được lưu trong model mail.activity của Odoo.
- Hoạt động cần liên kết đúng với Lead và người được giao.
- Nội dung, loại hoạt động và thời hạn phải theo cấu hình nghiệp vụ đã được nhóm xác nhận.
- Không tạo hoạt động trùng khi yêu cầu phân công được gửi lại.

### 2.3. Theo dõi Activity quá hạn

- Hệ thống kiểm tra thời hạn của hoạt động.
- Một hoạt động được xem là quá hạn khi date_deadline < ngày hiện tại và hoạt động chưa hoàn thành.
- Hoạt động có deadline bằng ngày hiện tại không được xem là quá hạn.
- Hoạt động đã hoàn thành không được cảnh báo quá hạn.
- Kết quả kiểm tra phải giúp quản lý nhận biết những công việc đang bị trễ.

### 2.4. Lưu lịch sử phân công

- Mỗi lần phân công cần có thông tin để truy vết.
- Sử dụng kho dữ liệu D7 – erp_assignment_log theo thiết kế của nhóm.
- Lịch sử cần thể hiện được Lead liên quan, kết quả phân công và thông tin người thực hiện.
- Không ghi đè lịch sử cũ khi có lần phân công mới.

## 3. Đặc tả Use Case (7 dòng)

| Mục | Nội dung |
|---|---|
| 1. Tên Use Case | Phân công Lead và tạo hoạt động chăm sóc đầu tiên |
| 2. Tác nhân | Chính: Quản lý kinh doanh. Phụ: Nhân viên kinh doanh, Scheduler/Cron |
| 3. Mô tả | Giao Lead cho nhân viên, tạo nhắc việc đầu tiên và cảnh báo quá hạn |
| 4. Tiền điều kiện | Người dùng đã đăng nhập và có quyền phân công; Lead tồn tại; có đội bán hàng để kiểm tra |
| 5. Luồng chính | Chọn Lead và chiến lược → kiểm tra quyền, Lead → lọc nhân viên trực → phân công → cập nhật `user_id` và ghi D7 → tạo Activity ở D6 → thông báo |
| 6. Luồng ngoại lệ | Không có quyền; Lead không tồn tại; đội rỗng; không có nhân viên trực; tạo Activity lỗi; yêu cầu gửi lại (không tạo trùng) |
| 7. Hậu điều kiện | Lead có người phụ trách; lịch sử được ghi; có đúng một Activity đầu tiên. Nếu lỗi phân công thì Lead giữ nguyên |

## 4. Flowchart – Quy trình hoạt động

### Luồng A: Phân công và tạo Activity

```mermaid
flowchart TD
    A([Bắt đầu]) --> B{"Có quyền và Lead hợp lệ?"}
    B -->|Không| E1[Báo lỗi, từ chối]
    B -->|Có| C{"Đội bán hàng rỗng?"}
    C -->|Có| E2[Báo lỗi: đội rỗng]
    C -->|Không| D{"Có nhân viên trực, active=True?"}
    D -->|Không| E3[Báo lỗi: không có nhân viên trực]
    D -->|Có| F["Phân công: RoundRobin hoặc PriorityBased"]
    F --> G["Cập nhật user_id (D1), ghi lịch sử (D7)"]
    G --> H{"Đã có Activity trùng?"}
    H -->|Có| I[Bỏ qua tạo trùng]
    H -->|Không| J["Tạo Activity đầu tiên (D6)"]
    J --> K{"Tạo thành công?"}
    K -->|Không| L[Ghi nhận lỗi, chờ đối soát]
    K -->|Có| M[Thông báo kết quả]
    I --> M
    E1 --> Z([Kết thúc])
    E2 --> Z
    E3 --> Z
    L --> Z
    M --> Z
```

### Luồng B: Quét Activity quá hạn

```mermaid
flowchart TD
    A([Bắt đầu: Cron]) --> B[Lấy Activity chưa hoàn thành]
    B --> C{"date_deadline #lt; today?"}
    C -->|Có| D[Cảnh báo quá hạn]
    C -->|Không| E[Tiếp tục theo dõi]
    D --> Z([Kết thúc])
    E --> Z
```

## 5. DFD – Sơ đồ luồng dữ liệu P4

### 5.1. Các thành phần

- Tác nhân ngoài: Quản lý kinh doanh, Nhân viên kinh doanh, Scheduler/Cron.
- D1: `crm.lead` / `res.users`, đọc Lead và quyền, cập nhật người phụ trách (`user_id`).
- D6: `mail.activity`, đọc và ghi hoạt động chăm sóc.
- D7: `erp_assignment_log`, ghi lịch sử phân công.

### 5.2. Sơ đồ

```mermaid
flowchart LR
    Mgr[Quản lý kinh doanh]
    Emp[Nhân viên kinh doanh]
    Cron[Scheduler / Cron]
    P4(["P4: Phân công Lead và quản lý Activity"])
    D1[("D1: crm.lead / res.users")]
    D6[("D6: mail.activity")]
    D7[("D7: erp_assignment_log")]

    Mgr -->|1. Yêu cầu phân công| P4
    D1 -->|2. Lead, quyền, nhân viên| P4
    P4 -->|3. Cập nhật user_id| D1
    P4 -->|4. Ghi lịch sử phân công| D7
    D6 -->|5. Activity hiện có| P4
    P4 -->|6. Tạo Activity đầu tiên| D6
    P4 -->|7. Kết quả phân công| Mgr
    P4 -->|8. Thông báo được giao| Emp
    Cron -->|9. Kích hoạt quét| P4
    D6 -->|10. Activity chưa hoàn thành| P4
    P4 -->|11. Cảnh báo quá hạn| Mgr
    P4 -->|12. Nhắc việc quá hạn| Emp
```

## 6. UML – Sơ đồ lớp

```mermaid
classDiagram
    class BaseAssignmentStrategy {
        <<abstract>>
        -int _current_index
        +assign(leads, employees) list
        #_get_available_employees(employees) list
        #_order_leads(leads)* list
    }
    class RoundRobinAssigner {
        #_order_leads(leads) list
    }
    class PriorityBasedAssigner {
        #_order_leads(leads) list
    }
    BaseAssignmentStrategy <|-- RoundRobinAssigner
    BaseAssignmentStrategy <|-- PriorityBasedAssigner
```

Kiểm tra quá hạn dùng hàm `is_overdue(activity, today=None)`.

## 7. ERD – Cột khóa ngoại phần P4

```mermaid
erDiagram
    CRM_LEAD ||--o{ MAIL_ACTIVITY : "res_model, res_id"
    RES_USERS ||--o{ MAIL_ACTIVITY : "user_id"
    CRM_LEAD ||--o{ ERP_ASSIGNMENT_LOG : "lead_id"
    RES_USERS ||--o{ ERP_ASSIGNMENT_LOG : "assigned_user_id"
    MAIL_ACTIVITY {
        int id PK
        string res_model
        int res_id
        int user_id FK
        int activity_type_id FK
        date date_deadline
    }
    ERP_ASSIGNMENT_LOG {
        int id PK
        int lead_id FK
        int assigned_user_id FK
        int create_uid FK
        string strategy_name
        datetime create_date
    }
```

`res_model` và `res_id` là liên kết đa hình của Odoo, không phải khóa ngoại cứng. Tên cột cần đối chiếu lại với schema của nhóm.

## 8. Kết quả mong đợi

- Phân công Lead theo chiến lược được chọn.
- Không phân công khi đội rỗng hoặc không có nhân viên trực.
- Tạo hoạt động chăm sóc đầu tiên, không trùng.
- Cảnh báo hoạt động chưa hoàn thành và quá hạn.
- Ghi lại lịch sử phân công.

## 9. SLA tạm (QT3) và ánh xạ Unit Test

**Mốc SLA tạm QT3:** phản hồi đầu tiên `24h`, leo thang `3–7–14 ngày` **[Chờ hỏi GV]**.

Unit test chỉ kiểm tra logic phân công và quá hạn. Ghi D7, tạo Activity, chống trùng và phân quyền thuộc tầng Integration, chưa có trong `flow4_assignment.py`.

| Unit test | Mục tiêu |
|---|---|
| `test_round_robin_multiple_leads` | Xoay vòng nhiều Lead |
| `test_round_robin_continues_between_calls` | Giữ vòng xoay (Round Robin) |
| `test_inactive_employee_is_skipped` | Bỏ qua người không trực |
| `test_no_available_employee_raises` | Danh sách rỗng hoặc toàn inactive → `ValueError` |
| `test_empty_leads_returns_empty` | Không có Lead |
| `test_priority_high_medium_low_order` | Thứ tự high → medium → low |
| `test_priority_same_tier_keeps_order` | Cùng hạng giữ thứ tự |
| `test_priority_continues_between_calls` | Giữ vòng xoay (Priority) |
| `test_priority_accepts_priority_tier` | Nhận `PriorityTier` từ Flow 3 |
| `test_invalid_id_raises` | ID không hợp lệ |
| `test_deadline_today_is_not_overdue` | Biên: hôm nay |
| `test_deadline_yesterday_is_overdue` | Biên: hôm qua |
| `test_completed_activity_is_not_overdue` | Đã hoàn thành |
| `test_future_none_and_datetime` | Tương lai, None, datetime |
