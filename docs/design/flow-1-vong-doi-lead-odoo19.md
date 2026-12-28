# Flow 1 – Vòng đời Lead/Cơ hội & Đóng Thắng/Mất

> **Phạm vi tài liệu:** Đây là tài liệu mô tả thiết kế nghiệp vụ và mô hình hóa Flow 1. Các sơ đồ lớp, DFD và ERD thể hiện mô hình đề xuất; cần đối chiếu với cấu hình và schema thực tế của Odoo 19.0 trước khi xem là kết quả triển khai kỹ thuật.

## 1. Mục tiêu thiết kế

Flow 1 tập trung thiết kế quy trình quản lý vòng đời Lead/Cơ hội trong hệ thống Odoo CRM. Quy trình bắt đầu từ khi tiếp nhận Lead, đánh giá điều kiện, chuyển đổi thành Opportunity, cập nhật giai đoạn xử lý trên Pipeline và kết thúc khi cơ hội được xác nhận Won hoặc Lost.

Thiết kế nhằm đảm bảo dữ liệu được quản lý thống nhất, trạng thái được cập nhật chính xác và người dùng có thể theo dõi tiến độ xử lý của từng cơ hội. Đồng thời, quy trình xác định cách ghi nhận lý do thất bại và xử lý trường hợp cần khôi phục cơ hội đã đóng Lost.

## 2. Phạm vi và đối tượng sử dụng

### 2.1. Phạm vi

Flow 1 bao gồm các nghiệp vụ:

- Tiếp nhận và quản lý Lead.
- Đánh giá và chuyển đổi Lead thành Opportunity.
- Cập nhật giai đoạn xử lý trên Pipeline.
- Đánh dấu Opportunity là Won.
- Đánh dấu Opportunity là Lost.
- Ghi nhận lý do Lost.
- Khôi phục Opportunity đã đóng Lost.

### 2.2. Đối tượng sử dụng

| Đối tượng | Vai trò |
|---|---|
| Salesperson | Tiếp nhận, cập nhật và xử lý Lead/Cơ hội. |
| Sales Manager | Theo dõi Pipeline và kết quả kinh doanh. |
| Odoo CRM System | Kiểm tra điều kiện và xử lý thay đổi trạng thái. |

## 3. Điều kiện trước và sau khi thực hiện

### 3.1. Preconditions

- Người dùng đã đăng nhập vào hệ thống Odoo.
- Phân hệ CRM đã được cài đặt và hoạt động.
- Người dùng có quyền truy cập chức năng quản lý Lead/Cơ hội.
- Pipeline và các giai đoạn xử lý đã được cấu hình.
- Danh sách lý do Lost đã được thiết lập.

### 3.2. Postconditions

Sau khi quy trình hoàn tất:

- Lead được tạo hoặc cập nhật trong hệ thống.
- Lead có thể được chuyển đổi thành Opportunity.
- Giai đoạn Opportunity được cập nhật theo thao tác của người dùng.
- Opportunity được ghi nhận kết quả Won hoặc Lost khi đóng.
- Lý do Lost được lưu cùng cơ hội khi có thông tin tương ứng.
- Dữ liệu được cập nhật để phục vụ theo dõi và báo cáo.

## 4. Input / Output Contract

### 4.1. Input

| Dữ liệu đầu vào | Mô tả |
|---|---|
| Lead information | Tên, thông tin liên hệ và nội dung Lead. |
| Stage | Giai đoạn hiện tại của Lead/Cơ hội. |
| Target stage | Giai đoạn người dùng muốn chuyển đến. |
| Lost reason | Lý do thất bại khi đóng cơ hội Lost. |
| User action | Thao tác tạo, cập nhật, chuyển đổi, đóng hoặc khôi phục. |

### 4.2. Output

| Kết quả đầu ra | Mô tả |
|---|---|
| Updated Lead | Lead được tạo hoặc cập nhật thành công. |
| Opportunity | Cơ hội được tạo từ Lead. |
| Updated Stage | Giai đoạn xử lý mới. |
| Won status | Cơ hội được xác nhận thành công. |
| Lost status | Cơ hội được xác nhận thất bại. |
| Lost reason | Lý do Lost được ghi nhận nếu có. |
| Error message | Thông báo khi thao tác không hợp lệ. |

## 5. Luồng xử lý nghiệp vụ

### 5.1. Luồng chính

1. Người dùng truy cập phân hệ CRM.
2. Người dùng tạo mới hoặc lựa chọn một Lead đã tồn tại.
3. Hệ thống kiểm tra và hiển thị thông tin Lead.
4. Người dùng đánh giá Lead và thực hiện chuyển đổi thành Opportunity.
5. Hệ thống tạo Opportunity và đưa vào Pipeline.
6. Người dùng cập nhật giai đoạn xử lý theo tiến độ thực tế.
7. Khi quá trình xử lý kết thúc, người dùng lựa chọn kết quả Won hoặc Lost.
8. Hệ thống cập nhật trạng thái và lưu thông tin tương ứng.

### 5.2. Luồng thay thế

| Mã | Tình huống | Cách xử lý |
|---|---|---|
| A1 | Lead chưa đủ điều kiện chuyển đổi | Tiếp tục lưu và cập nhật Lead. |
| A2 | Opportunity chưa thể đóng | Giữ nguyên trạng thái hiện tại. |
| A3 | Opportunity đạt kết quả kinh doanh | Chuyển sang trạng thái Won. |
| A4 | Opportunity không đạt kết quả | Chuyển sang trạng thái Lost. |
| A5 | Người dùng muốn xử lý lại cơ hội Lost | Thực hiện khôi phục nếu được hỗ trợ. |

### 5.3. Luồng ngoại lệ

| Mã | Ngoại lệ | Kết quả mong đợi |
|---|---|---|
| E1 | Lead thiếu thông tin cần thiết | Yêu cầu bổ sung thông tin. |
| E2 | Giai đoạn đích không hợp lệ | Không thực hiện chuyển giai đoạn. |
| E3 | Không tìm thấy Opportunity | Thông báo dữ liệu không tồn tại. |
| E4 | Lý do Lost không hợp lệ | Yêu cầu chọn lý do hợp lệ nếu nghiệp vụ yêu cầu. |
| E5 | Người dùng không có quyền | Từ chối thao tác và thông báo lỗi. |

## 6. Use Case

### 6.1. Use Case Diagram

```mermaid
flowchart LR
    Sales["Salesperson"]
    Manager["Sales Manager"]

    subgraph CRM["Odoo CRM"]
        UC1(["Quản lý Lead"])
        UC2(["Chuyển Lead thành Opportunity"])
        UC3(["Cập nhật Pipeline"])
        UC4(["Đóng Opportunity Won"])
        UC5(["Đóng Opportunity Lost"])
        UC6(["Ghi nhận lý do Lost"])
        UC7(["Khôi phục Opportunity Lost"])
        UC8(["Kiểm tra điều kiện xử lý"])
    end

    Sales --> UC1
    Sales --> UC2
    Sales --> UC3
    Sales --> UC4
    Sales --> UC5
    Sales --> UC7
    Manager --> UC3
    Manager --> UC4
    Manager --> UC5

    UC2 -.->|"<<include>>"| UC8
    UC4 -.->|"<<include>>"| UC8
    UC5 -.->|"<<include>>"| UC8
    UC6 -.->|"<<include>>"| UC5
```

### 6.2. Đặc tả Use Case: Đóng Opportunity Lost

| Thành phần | Nội dung |
|---|---|
| Use Case ID | UC-05 |
| Use Case Name | Đóng Opportunity Lost |
| Actor | Salesperson |
| Preconditions | Opportunity tồn tại và đang trong quá trình xử lý. |
| Trigger | Người dùng chọn Mark as Lost. |
| Main Flow | Hệ thống hiển thị hộp thoại Lost Reason; người dùng lựa chọn lý do nếu có; xác nhận thao tác; hệ thống cập nhật trạng thái Lost. |
| Postconditions | Opportunity được đánh dấu Lost và lưu thông tin lý do tương ứng. |

### 6.3. Quan hệ Include và Extend

- **Include:** Chuyển Lead thành Opportunity, Đóng Opportunity Won và Đóng Opportunity Lost đều thực hiện kiểm tra điều kiện xử lý trước khi hoàn tất.
- **Extend:** Ghi nhận lý do Lost là nghiệp vụ bổ sung cho quá trình đóng Opportunity Lost khi thông tin lý do không bắt buộc.

Nếu nghiệp vụ quy định lý do Lost là bắt buộc thì quan hệ này cần chuyển thành Include và hệ thống phải kiểm tra trước khi đóng.

## 7. Acceptance Criteria – Given / When / Then

| Given | When | Then |
|---|---|---|
| Lead tồn tại trong CRM | Người dùng mở Lead | Hệ thống hiển thị thông tin Lead. |
| Lead đủ điều kiện chuyển đổi | Người dùng chọn Convert to Opportunity | Hệ thống tạo Opportunity. |
| Opportunity đang xử lý | Người dùng chọn giai đoạn hợp lệ | Hệ thống cập nhật Pipeline. |
| Opportunity đang xử lý | Người dùng chọn Mark as Won | Hệ thống chuyển trạng thái Won. |
| Opportunity đang xử lý | Người dùng chọn Mark as Lost | Hệ thống chuyển trạng thái Lost theo quy tắc nghiệp vụ. |
| Opportunity đã Lost | Người dùng chọn khôi phục | Hệ thống đưa cơ hội trở lại quá trình xử lý nếu thao tác được hỗ trợ. |

## 8. Activity Diagram – Quy trình xử lý Lead/Cơ hội

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[/Tiếp nhận thông tin Lead/]
    B --> C[(Lưu dữ liệu Lead)]
    C --> D{Đủ điều kiện chuyển đổi?}

    D -->|Không| E[Tiếp tục cập nhật Lead]
    E --> F([Kết thúc])

    D -->|Có| G[Chuyển Lead thành Opportunity]
    G --> H[(Lưu dữ liệu Opportunity)]
    H --> I[Đưa vào Pipeline]
    I --> J[Theo dõi và cập nhật giai đoạn]

    J --> K{Kết quả xử lý?}
    K -->|Tiếp tục| J
    K -->|Won| L[Đóng Opportunity Won]
    K -->|Lost| M[Đóng Opportunity Lost]

    M --> N[/Ghi nhận lý do Lost nếu có/]
    N --> O[(Lưu trạng thái và lý do Lost)]
    O --> P{Có khôi phục?}

    P -->|Có| Q[Khôi phục Opportunity]
    Q --> J
    P -->|Không| R([Kết thúc])

    L --> S[(Lưu trạng thái Won)]
    S --> R
```

## 9. Data Flow Diagram – DFD Level 1

### 9.1. Thành phần dữ liệu

| Ký hiệu | Thành phần | Vai trò |
|---|---|---|
| E1 | Salesperson | Người thực hiện thao tác trên CRM. |
| P1 | Lead/Opportunity Pipeline Management | Xử lý vòng đời Lead và Opportunity. |
| D1 | crm_lead | Lưu thông tin Lead và Opportunity. |
| D2 | crm_stage | Lưu thông tin giai đoạn Pipeline. |
| D3 | crm_lost_reason | Lưu danh sách lý do Lost. |

### 9.2. Sơ đồ DFD Level 1

```mermaid
flowchart LR
    E1["E1 - Salesperson"]

    P1(("P1 - Lead/Opportunity Pipeline Management"))

    D1[("D1 - crm_lead")]
    D3a[("D3 - crm_stage")]
    D3b[("D3 - crm_lost_reason")]

    E1 -->|"Thông tin Lead / thao tác"| P1
    P1 -->|"Kết quả xử lý / thông báo"| E1

    D1 -->|"Thông tin Lead và Opportunity"| P1
    D3a -->|"Thông tin giai đoạn"| P1
    D3b -->|"Danh sách lý do Lost"| P1

    P1 -->|"Tạo / cập nhật Lead và Opportunity"| D1
```

### 9.3. Mô tả luồng dữ liệu

- Salesperson gửi thông tin và thao tác đến tiến trình P1.
- P1 đọc dữ liệu Lead/Opportunity từ D1.
- P1 đọc danh sách giai đoạn từ crm_stage.
- P1 đọc danh sách lý do Lost từ crm_lost_reason.
- P1 xử lý yêu cầu và cập nhật dữ liệu Lead/Opportunity vào D1.
- Kết quả xử lý được trả về cho người dùng.

## 10. UML Class Diagram

```mermaid
classDiagram
    class BaseStagePolicy {
        <<abstract>>
        +can_transition(current_stage, target_stage) bool
        +validate_transition(current_stage, target_stage) bool
    }

    class StandardPipelinePolicy {
        +can_transition(current_stage, target_stage) bool
    }

    class ClosedLostPolicy {
        +can_transition(current_stage, target_stage) bool
        +validate_lost_reason(lost_reason_id) bool
    }

    class LeadOpportunity {
        +int id
        +string name
        +int stage_id
        +int lost_reason_id
        +string status
        +update_stage()
        +mark_won()
        +mark_lost()
        +restore()
    }

    class CRMStage {
        +int id
        +string name
        +int sequence
        +bool is_won
        +bool fold
    }

    class CRMLostReason {
        +int id
        +string name
        +bool active
    }

    class OpportunityStatus {
        <<enumeration>>
        NEW
        QUALIFIED
        PROPOSITION
        WON
        LOST
    }

    BaseStagePolicy <|-- StandardPipelinePolicy
    BaseStagePolicy <|-- ClosedLostPolicy

    LeadOpportunity --> CRMStage : stage_id
    LeadOpportunity --> CRMLostReason : lost_reason_id
    LeadOpportunity --> OpportunityStatus : status
    BaseStagePolicy ..> LeadOpportunity : validates
```

### 10.1. Mô tả các lớp

| Lớp | Trách nhiệm |
|---|---|
| BaseStagePolicy | Lớp trừu tượng định nghĩa quy tắc chuyển giai đoạn. |
| StandardPipelinePolicy | Xử lý quy tắc chuyển đổi giữa các giai đoạn thông thường. |
| ClosedLostPolicy | Xử lý quy tắc liên quan đến trạng thái Lost. |
| LeadOpportunity | Đại diện cho Lead hoặc Opportunity và các thao tác nghiệp vụ. |
| CRMStage | Quản lý thông tin các giai đoạn Pipeline. |
| CRMLostReason | Quản lý danh sách lý do Lost. |
| OpportunityStatus | Tập hợp các trạng thái được sử dụng trong quy trình. |

## 11. ERD – Entity Relationship Diagram

```mermaid
erDiagram
    CRM_LEAD {
        int id PK
        string name
        string contact_name
        string email_from
        string phone
        int partner_id FK
        int stage_id FK
        int user_id FK
        int lost_reason_id FK
        boolean active
        datetime create_date
        datetime write_date
    }

    CRM_STAGE {
        int id PK
        string name
        int sequence
        boolean is_won
        boolean fold
        boolean active
    }

    CRM_LOST_REASON {
        int id PK
        string name
        boolean active
    }

    RES_PARTNER {
        int id PK
        string name
        string email
        string phone
    }

    RES_USERS {
        int id PK
        string login
        int partner_id FK
    }

    CRM_STAGE ||--o{ CRM_LEAD : "stage_id"
    CRM_LOST_REASON o|--o{ CRM_LEAD : "lost_reason_id"
    RES_PARTNER o|--o{ CRM_LEAD : "partner_id"
    RES_USERS o|--o{ CRM_LEAD : "user_id"
```

**Lưu ý:** ERD trên là mô hình dữ liệu phục vụ thiết kế nghiệp vụ, sử dụng các trường liên kết tiêu biểu của Odoo CRM. Cần đối chiếu với schema thực tế Odoo 19.0 trước khi xem đây là sơ đồ database triển khai chính thức.

## 12. Enum và Constants

### 12.1. Opportunity Status

| Constant | Ý nghĩa |
|---|---|
| NEW | Lead mới tiếp nhận. |
| QUALIFIED | Đã được đánh giá đủ điều kiện. |
| PROPOSITION | Đang ở giai đoạn đề xuất. |
| WON | Cơ hội thành công. |
| LOST | Cơ hội thất bại. |

### 12.2. Quy tắc trạng thái

- **NEW:** Lead mới được tạo hoặc tiếp nhận.
- **QUALIFIED:** Lead đã được đánh giá và đủ điều kiện xử lý tiếp.
- **PROPOSITION:** Opportunity đang trong giai đoạn đề xuất.
- **WON:** Opportunity đạt được kết quả kinh doanh mong muốn.
- **LOST:** Opportunity không đạt được kết quả kinh doanh mong muốn.

Các trạng thái trên được sử dụng để thống nhất cách biểu diễn vòng đời Lead/Opportunity trong tài liệu thiết kế. Việc ánh xạ với tên Stage thực tế cần căn cứ vào cấu hình Pipeline của hệ thống Odoo.

## 13. Kết luận

Flow 1 xác định quy trình quản lý vòng đời Lead/Opportunity trong Odoo CRM từ giai đoạn tiếp nhận, đánh giá, chuyển đổi đến khi đóng cơ hội với kết quả Won hoặc Lost.

Thông qua việc xác định điều kiện xử lý, luồng dữ liệu, các lớp nghiệp vụ và mô hình quan hệ dữ liệu, thiết kế giúp làm rõ trách nhiệm của từng thành phần trong hệ thống. Đây là cơ sở để triển khai các quy tắc xử lý Pipeline, kiểm soát trạng thái và xây dựng các bài kiểm thử tương ứng trong những bước tiếp theo.
