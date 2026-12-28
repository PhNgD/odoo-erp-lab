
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

## 3. Use Case

**Tên Use Case:** Phân công Lead và tạo hoạt động chăm sóc đầu tiên.

**Tác nhân chính:** Quản lý kinh doanh.

**Tác nhân phụ:** Nhân viên kinh doanh.

**Tiền điều kiện:**
- Người dùng đã đăng nhập.
- Người dùng có quyền phân công Lead.
- Lead tồn tại trong hệ thống.
- Có danh sách nhân viên hoặc đội bán hàng để kiểm tra.

**Luồng chính (7 bước):**

1. Quản lý mở Lead cần phân công và chọn phương thức phân công.
2. Hệ thống kiểm tra quyền của người dùng và thông tin Lead.
3. Hệ thống lấy danh sách nhân viên đủ điều kiện nhận Lead.
4. Hệ thống thực hiện phân công theo chiến lược đã chọn.
5. Hệ thống cập nhật người phụ trách và ghi lịch sử vào D7.
6. Hệ thống tạo hoạt động chăm sóc đầu tiên trong D6 – mail.activity.
7. Hệ thống thông báo kết quả để quản lý và nhân viên theo dõi.

**Luồng ngoại lệ:**
- Không có nhân viên phù hợp: thông báo không thể phân công.
- Lead không tồn tại: dừng thao tác và báo lỗi.
- Người dùng không có quyền: từ chối yêu cầu.
- Tạo Activity thất bại: ghi nhận lỗi, không báo toàn bộ quy trình đã hoàn thành.
- Yêu cầu được gửi lại: kiểm tra chống tạo trùng.

**Hậu điều kiện:**
- Lead được cập nhật người phụ trách nếu phân công thành công.
- Activity đầu tiên được tạo theo quy tắc đã xác nhận.
- Lịch sử phân công được ghi nhận.
- Các trường hợp lỗi được thông báo rõ ràng.

## 4. Flowchart – Quy trình hoạt động
```mermaid
flowchart TD
    subgraph FlowA[Luồng A: Phân công & tạo Activity]
        A1([Bắt đầu]) --> A2[Kiểm tra quyền & Lead hợp lệ]
        A2 --> A3[Lọc nhân viên active=True]
        A3 --> A4{Có nhân viên?}
        A4 -- Không --> A5[Báo lỗi / Fallback]
        A4 -- Có --> A6[Chọn theo RoundRobin / PriorityTier]
        A6 --> A7[Ghi D7 erp_assignment_log]
        A7 --> A8{Đã tồn tại Activity trùng?}
        A8 -- Có --> A9[Bỏ qua tạo trùng]
        A8 -- Không --> A10[Tạo Activity đầu tiên tại D6]
        A9 --> A11([Kết thúc])
        A10 --> A11
        A5 --> A11
    end

    subgraph FlowB[Luồng B: Quét Activity quá hạn]
        B1([Bắt đầu]) --> B2[Lấy Activity chưa done]
        B2 --> B3{deadline < today?}
        B3 -- Có --> B4[Cảnh báo quá hạn / SLA]
        B3 -- Không --> B5[Giữ trạng thái theo dõi]
        B4 --> B6([Kết thúc])
        B5 --> B6
    end
```
<img width="702" height="2000" alt="flow-4-activity drawio (3)" src="https://github.com/user-attachments/assets/efb645d5-1fb0-4ebf-a55a-a058831970c5" />




## 5. DFD – Sơ đồ luồng dữ liệu P4

### 5.1. Các thành phần

- Tác nhân ngoài: Quản lý kinh doanh, Nhân viên kinh doanh, Scheduler / Cron (kích hoạt quét quá hạn) .
- D1: Kho dữ liệu 'crm.lead'/'res.users' (Lead) – đọc thông tin Lead quyền và cập nhật người phụ trách ('owner_id') theo schema nhóm.
- D6: Kho dữ liệu mail.activity – đọc và ghi hoạt động chăm sóc.
- D7: Kho dữ liệu erp_assignment_log – ghi lịch sử phân công.

### 5.2. Luồng dữ liệu

1. Quản lý gửi yêu cầu phân công Lead.
2. P4 đọc thông tin Lead từ D1.
3. P4 kiểm tra danh sách nhân viên và thực hiện chiến lược phân công.
4. P4 cập nhật người phụ trách của Lead tại D1.
5. P4 ghi lịch sử phân công vào D7.
6. P4 tạo hoạt động chăm sóc đầu tiên vào D6.
7. P4 đọc hoạt động tại D6 để kiểm tra deadline.
8. P4 trả kết quả và cảnh báo quá hạn cho người dùng.

### 5.3. Phạm vi truy cập dữ liệu

| Kho dữ liệu | Thao tác của P4 |
|---|---|
| D1 – Lead | Đọc và cập nhật theo quyền |
| D6 – mail.activity | Đọc và ghi |
| D7 – erp_assignment_log | Ghi lịch sử |
```mermaid
flowchart LR
    Mgr["Quản lý kinh doanh"]
    Emp["Nhân viên kinh doanh"]
    Cron["Scheduler / Cron"]

    P4(["P4: Phân công Lead & Quản lý Activity"])

    D1[("D1: crm.lead / res.users")]
    D6[("D6: mail.activity")]
    D7[("D7: erp_assignment_log")]

    Mgr -->|"1. Yêu cầu phân công Lead"| P4
    P4 -->|"2. Đọc Lead & quyền"| D1
    D1 -->|"3. Thông tin Lead & quyền"| P4
    P4 -->|"4. Cập nhật owner_id (không ghi đè lịch sử)"| D1
    P4 -->|"5. Ghi lịch sử phân công"| D7
    P4 -->|"6. Đọc kiểm tra trùng & tạo Activity đầu tiên"| D6
    P4 -->|"7. Kết quả phân công & tạo Activity"| Mgr
    P4 -->|"8. Thông báo Lead / Activity được giao"| Emp

    Cron -->|"9. Kích hoạt quét quá hạn định kỳ"| P4
    P4 -->|"10. Đọc Activity chưa hoàn thành"| D6
    P4 -->|"11. Cảnh báo quá hạn / SLA tạm QT3"| Mgr
    P4 -->|"12. Nhắc việc quá hạn"| Emp
```
Lưu ý: Tên trường và khóa ngoại cụ thể phải đối chiếu từ data dictionary/schema của nhóm trước khi chốt ERD và code.

## 6. UML – Sơ đồ lớp

```mermaid
classDiagram
    class BaseAssigner {
        <<abstract>>
        #_get_available_employees(employees)
    }

    class RoundRobinAssigner {
        -int _current_index
        +select_employee(lead, employees)
    }

    class PriorityBasedAssigner {
        -int _current_index
        +select_employee(lead, employees)
    }

    class AssignmentService {
        +assign_lead(lead, employees)
        +create_initial_activity(...)
    }

    BaseAssigner <|-- RoundRobinAssigner
    BaseAssigner <|-- PriorityBasedAssigner
    AssignmentService --> BaseAssigner
```

## 7. ERD – Quan hệ dữ liệu

P4 sử dụng ba kho dữ liệu đã được chỉ định trong tài liệu nhóm:

- D1: Lead.
- D6: mail.activity.
- D7: erp_assignment_log.

Quan hệ nghiệp vụ:

- Một Lead có thể có nhiều Activity trong quá trình chăm sóc.
- Một Lead có thể có nhiều bản ghi lịch sử phân công.
- Mỗi Activity phải liên kết đúng hồ sơ nguồn và người thực hiện theo schema Odoo.
- Mỗi bản ghi lịch sử phải liên kết được với Lead và các đối tượng liên quan theo schema thực tế.

**Lưu ý về khóa ngoại:** Chỉ điền tên cột FK sau khi kiểm tra model và database thực tế. Không tự đặt tên cột trong sơ đồ.
erDiagram
    ERP_ASSIGNMENT_LOG {
        int id PK
        int lead_id FK
        int employee_id FK
        varchar strategy
        datetime assigned_at
    }
    MAIL_ACTIVITY {
        int id PK
        int res_id FK
        int user_id FK
        varchar activity_type
        date date_deadline
        varchar state
    }
    MAIL_ACTIVITY ||--o{ ERP_ASSIGNMENT_LOG : traces_flow_4

## 8. Kết quả mong đợi

Sau khi hoàn thành P4, hệ thống cần hỗ trợ:
- Phân công Lead theo phương thức được lựa chọn.
- Không phân công khi không có nhân viên phù hợp.
- Tạo hoạt động chăm sóc đầu tiên.
- Theo dõi hoạt động chưa hoàn thành và quá hạn.
- Ghi lại lịch sử phân công để quản lý kiểm tra.
- Có thể kiểm thử riêng từng chiến lược và các trường hợp biên.
## 9. SLA tạm (QT3) & Ánh xạ Unit Test

- **Mốc SLA tạm QT3:** Phản hồi đầu tiên `24h` / leo thang `3–7–14 ngày` **[Chờ hỏi GV]**.

| Unit test | Mục tiêu kiểm thử |
| :--- | :--- |
| `test_round_robin_all_inactive_returns_none` | Toàn bộ nhân viên `active=False` |
| `test_priority_empty_and_all_inactive_returns_none` | Danh sách rỗng & toàn bộ inactive |
| `test_priority_medium_matches_constants_and_rotates` | Khớp `PriorityTier.MEDIUM` & xoay vòng |
| `test_stable_order_same_priority_and_service_dedup` | Giữ thứ tự cùng hạng & chống trùng Activity |
| `test_is_overdue_boundaries_and_guards` | Biên `deadline < today`, `==`, `>`, `datetime`, guard `id` |


