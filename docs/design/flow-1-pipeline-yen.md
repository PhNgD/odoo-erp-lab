# Flow 1 – Vòng đời Lead/Cơ hội & Đóng Thắng/Mất

## 1. Mục tiêu thiết kế

Flow 1 tập trung thiết kế quy trình quản lý vòng đời Lead/Cơ hội trong hệ thống Odoo CRM. Quy trình bắt đầu từ khi tiếp nhận Lead, đánh giá điều kiện, chuyển đổi thành Opportunity, cập nhật giai đoạn xử lý trên Pipeline và kết thúc khi cơ hội được xác nhận Won hoặc Lost.

Thiết kế nhằm đảm bảo dữ liệu được quản lý thống nhất, trạng thái được cập nhật chính xác và người dùng có thể theo dõi tiến độ xử lý của từng cơ hội. Đồng thời, quy trình xác định cách ghi nhận lý do thất bại, khôi phục cơ hội đã đóng Lost và lưu trữ bản ghi mà không xóa cứng dữ liệu.

## 2. Phạm vi và đối tượng sử dụng

### 2.1. Phạm vi

Flow 1 bao gồm các nghiệp vụ:

- Tiếp nhận và quản lý Lead.
- Đánh giá và chuyển đổi Lead thành Opportunity.
- Cập nhật giai đoạn xử lý trên Pipeline.
- Đánh dấu Opportunity là Won.
- Đánh dấu Opportunity là Lost.
- Ghi nhận lý do Lost bắt buộc.
- Khôi phục Opportunity đã đóng Lost.
- Lưu trữ bản ghi bằng cơ chế Archive thay vì xóa cứng.

### 2.2. Đối tượng sử dụng

| Đối tượng | Vai trò |
|---|---|
| Salesperson | Tiếp nhận, cập nhật và xử lý Lead/Cơ hội. |
| Sales Manager | Theo dõi Pipeline, giám sát và quản lý kết quả kinh doanh. |
| Odoo CRM System | Tiếp nhận thao tác, kiểm tra điều kiện và xử lý thay đổi trạng thái theo cấu hình hệ thống. |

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
- Lead đủ điều kiện được chuyển đổi thành Opportunity theo quy tắc nghiệp vụ.
- Giai đoạn Opportunity được cập nhật theo đúng trình tự Pipeline.
- Opportunity được ghi nhận kết quả Won hoặc Lost khi đóng.
- Khi Opportunity được đóng Lost, hệ thống bắt buộc lưu lý do Lost hợp lệ.
- Opportunity đã đóng Lost có thể được khôi phục về giai đoạn mở hợp lệ.
- Dữ liệu không bị xóa cứng; trường hợp cần loại khỏi danh sách hoạt động sử dụng cơ chế Archive (`active = False`).
- Dữ liệu được cập nhật để phục vụ theo dõi và báo cáo.

## 4. Input / Output Contract

### 4.1. Input

| Dữ liệu đầu vào | Mô tả |
|---|---|
| Lead information | Tên và thông tin liên hệ của Lead. |
| Current stage | Giai đoạn hiện tại của Lead/Cơ hội. |
| Target stage | Giai đoạn người dùng muốn chuyển đến. |
| Lost reason ID | Mã lý do Lost bắt buộc khi đóng cơ hội Thua; ở tầng service phải là số nguyên dương. |
| Previous stage | Giai đoạn mở hợp lệ trước khi cơ hội được đóng, phục vụ khôi phục. |
| User action | Thao tác tạo, cập nhật, chuyển đổi, đóng, khôi phục hoặc lưu trữ. |

### 4.2. Output

| Kết quả đầu ra | Mô tả |
|---|---|
| Updated Lead | Lead được tạo hoặc cập nhật thành công. |
| Opportunity | Cơ hội được tạo từ Lead. |
| Updated Stage | Giai đoạn xử lý mới sau khi kiểm tra hợp lệ. |
| Won status | Cơ hội được xác nhận thành công. |
| Lost status | Cơ hội được xác nhận thất bại. |
| Lost reason | Lý do Lost được lưu cùng cơ hội sau khi xác minh hợp lệ. |
| Restored status | Giai đoạn mở hợp lệ được khôi phục. |
| Archived record | Bản ghi được lưu trữ bằng `active = False`. |
| Error message | Thông báo khi dữ liệu thiếu hoặc thao tác không hợp lệ. |

## 5. Luồng xử lý nghiệp vụ

### 5.1. Luồng chính

1. Người dùng truy cập phân hệ CRM.
2. Người dùng tạo mới hoặc lựa chọn một Lead đã tồn tại.
3. Hệ thống kiểm tra và hiển thị thông tin Lead.
4. Người dùng đánh giá Lead và thực hiện chuyển đổi thành Opportunity khi đáp ứng điều kiện nghiệp vụ.
5. Hệ thống tạo Opportunity và đưa vào Pipeline.
6. Người dùng cập nhật giai đoạn xử lý theo đúng trình tự Pipeline, không được nhảy cóc hoặc chuyển ngược giai đoạn.
7. Khi quá trình xử lý kết thúc, người dùng lựa chọn kết quả Won hoặc Lost.
8. Nếu chọn Won, hệ thống kiểm tra điều kiện đóng Thắng. Chỉ Opportunity đang ở giai đoạn Proposition mới được đóng Won.
9. Nếu chọn Lost, hệ thống yêu cầu người dùng chọn lý do Lost.
10. Hệ thống kiểm tra Lost reason ID có kiểu số nguyên và giá trị dương, đồng thời kiểm tra điều kiện đóng.
11. Tại tầng Odoo ORM, hệ thống cần xác minh lý do Lost được chọn tồn tại trong danh sách lý do Lost trước khi lưu bản ghi.
12. Hệ thống lưu trạng thái cùng thông tin liên quan.
13. Nếu cần khôi phục cơ hội đã đóng Lost, hệ thống kiểm tra trạng thái hiện tại phải là Lost và giai đoạn khôi phục phải thuộc một trong các giai đoạn mở hợp lệ.
14. Nếu cần loại bản ghi khỏi danh sách hoạt động, người dùng thực hiện Archive thay vì xóa cứng.

### 5.2. Luồng thay thế

| Mã | Tình huống | Cách xử lý |
|---|---|---|
| A1 | Lead chưa đủ điều kiện chuyển đổi | Tiếp tục lưu và cập nhật Lead. |
| A2 | Opportunity chưa thể đóng | Giữ nguyên trạng thái hiện tại. |
| A3 | Opportunity đạt kết quả kinh doanh | Kiểm tra điều kiện và chuyển sang Won. |
| A4 | Opportunity không đạt kết quả | Yêu cầu chọn lý do Lost hợp lệ trước khi xác nhận. |
| A5 | Người dùng muốn xử lý lại cơ hội đã đóng | Kiểm tra điều kiện và khôi phục về giai đoạn mở hợp lệ. |
| A6 | Người dùng muốn loại bản ghi khỏi danh sách hoạt động | Thực hiện Archive (`active = False`) thay vì xóa cứng. |

### 5.3. Luồng ngoại lệ

| Mã | Ngoại lệ | Kết quả mong đợi |
|---|---|---|
| E1 | Lead thiếu thông tin cần thiết | Yêu cầu bổ sung thông tin. |
| E2 | Giai đoạn đích không hợp lệ, bị nhảy cóc hoặc chuyển ngược | Không thực hiện chuyển giai đoạn. |
| E3 | Không tìm thấy Opportunity | Thông báo dữ liệu không tồn tại. |
| E4 | Người dùng đóng Lost nhưng chưa chọn lý do | Từ chối thao tác và yêu cầu chọn lý do Lost. |
| E5 | Lost reason ID không phải số nguyên dương | Không cho phép đóng Lost. |
| E6 | Lost reason ID không tồn tại trong danh sách lý do Lost | Tầng Odoo ORM từ chối lưu bản ghi. |
| E7 | Người dùng khôi phục từ trạng thái không phải Lost | Từ chối thao tác khôi phục. |
| E8 | Giai đoạn khôi phục không hợp lệ | Từ chối thao tác khôi phục. |
| E9 | Người dùng không có quyền | Từ chối thao tác và thông báo lỗi. |
| E10 | Người dùng thực hiện xóa cứng bản ghi | Không cho phép theo quy tắc nghiệp vụ; sử dụng cơ chế Archive nếu cần. |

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
        UC7(["Khôi phục Opportunity đã đóng"])
        UC8(["Kiểm tra điều kiện xử lý"])
        UC9(["Lưu trữ bản ghi"])
    end

    Sales --> UC1
    Sales --> UC2
    Sales --> UC3
    Sales --> UC4
    Sales --> UC5
    Sales --> UC7
    Sales --> UC9

    Manager --> UC3
    Manager --> UC4
    Manager --> UC5
    Manager --> UC7
    Manager --> UC9

    UC2 -.->|"<<include>>"| UC8
    UC4 -.->|"<<include>>"| UC8
    UC5 -.->|"<<include>>"| UC6
    UC5 -.->|"<<include>>"| UC8
    UC7 -.->|"<<include>>"| UC8
```

### 6.2. Đặc tả Use Case: Đóng Opportunity Lost

| Thành phần | Nội dung |
|---|---|
| Use Case ID | UC-05 |
| Use Case Name | Đóng Opportunity Lost |
| Primary Actor | Salesperson |
| Secondary Actor | Sales Manager (nếu được phân quyền) |
| Preconditions | Opportunity tồn tại, đang ở giai đoạn chưa đóng và người dùng có quyền thực hiện thao tác. Danh sách lý do Lost đã được thiết lập. |
| Trigger | Người dùng chọn chức năng Mark as Lost. |
| Main Success Scenario | 1. Người dùng chọn Mark as Lost. 2. Hệ thống hiển thị hộp thoại chọn Lost Reason. 3. Người dùng chọn lý do Lost. 4. Hệ thống kiểm tra dữ liệu đầu vào và điều kiện đóng. 5. Tầng xử lý nghiệp vụ kiểm tra Lost reason ID là số nguyên dương. 6. Tầng Odoo ORM xác minh lý do Lost tồn tại. 7. Hệ thống cập nhật trạng thái Lost và lưu lý do. 8. Hệ thống thông báo kết quả thành công. |
| Alternative/Exception Flows | **A1 – Hủy thao tác:** Người dùng đóng hộp thoại hoặc chọn Cancel; hệ thống không thay đổi trạng thái Opportunity. **E1 – Thiếu lý do:** Người dùng xác nhận khi chưa chọn Lost Reason; hệ thống yêu cầu chọn lý do và không cho phép hoàn tất. **E2 – ID không hợp lệ:** Lost reason ID không phải số nguyên dương; tầng service từ chối thao tác. **E3 – Lý do không tồn tại:** ID không tham chiếu đến lý do Lost hợp lệ trong database; tầng ORM từ chối lưu. **E4 – Opportunity đã đóng:** Opportunity đang ở trạng thái Won hoặc Lost; hệ thống giữ nguyên trạng thái và thông báo lỗi. **E5 – Không đủ quyền:** Người dùng không có quyền thực hiện; hệ thống từ chối thao tác. |
| Postconditions | Opportunity được cập nhật trạng thái Lost và lưu lý do Lost hợp lệ. Bản ghi vẫn được lưu trong hệ thống, không bị xóa cứng. Nếu thao tác thất bại, dữ liệu trạng thái ban đầu được giữ nguyên. |
| Special Requirements | Lý do Lost là bắt buộc; Lost reason ID phải là số nguyên dương ở tầng service và phải tồn tại trong danh sách lý do Lost ở tầng ORM; không cho phép chuyển tiếp từ trạng thái đã đóng; không xóa cứng bản ghi. |
| Extension Points | Không có extension point tùy chọn. Việc ghi nhận lý do Lost là bước bắt buộc của UC-05 và được thể hiện bằng quan hệ `include` với UC-06. |

### 6.3. Quan hệ Include và Extend

- **Include:** UC-05 – Đóng Opportunity Lost bắt buộc gọi UC-06 – Ghi nhận lý do Lost để lưu lý do thất bại.
- **Include:** UC-05 thực hiện UC-08 – Kiểm tra điều kiện xử lý trước khi hoàn tất thao tác đóng Lost.
- **Include:** UC-02 – Chuyển Lead thành Opportunity và UC-04 – Đóng Opportunity Won cũng thực hiện UC-08 – Kiểm tra điều kiện xử lý.
- **Include:** UC-07 – Khôi phục Opportunity đã đóng thực hiện UC-08 để kiểm tra trạng thái hiện tại và giai đoạn khôi phục.
- **Không sử dụng Extend cho UC-06:** Vì ghi nhận lý do Lost là bước bắt buộc, không phải nghiệp vụ tùy chọn.

### 6.4. Quy tắc lưu trữ bản ghi

- Không xóa cứng Lead/Opportunity theo quy tắc nghiệp vụ của Flow 1.
- Khi cần loại bản ghi khỏi danh sách hoạt động, sử dụng cơ chế Archive.
- Bản ghi được lưu trữ bằng cách cập nhật `active = False`.
- Helper `can_hard_delete()` trong lớp `ClosedLostPolicy` trả về `False`, thể hiện quy tắc nghiệp vụ không cho phép xóa cứng.
- `can_hard_delete()` là helper của tầng service, không tự động chặn thao tác ORM `unlink()`.
- Việc ngăn chặn thực tế thao tác ORM `unlink()` cần được triển khai hoặc kiểm soát tại tầng Odoo model nếu phạm vi kỹ thuật yêu cầu.

## 7. Acceptance Criteria – Given / When / Then

| Given | When | Then |
|---|---|---|
| Lead tồn tại trong CRM | Người dùng mở Lead | Hệ thống hiển thị thông tin Lead. |
| Lead đủ điều kiện chuyển đổi | Người dùng chọn Convert to Opportunity | Hệ thống tạo Opportunity. |
| Opportunity đang xử lý | Người dùng chọn giai đoạn kế tiếp hợp lệ | Hệ thống cập nhật Pipeline. |
| Opportunity đang ở giai đoạn NEW | Người dùng chuyển trực tiếp sang PROPOSITION | Hệ thống từ chối vì không được nhảy cóc. |
| Opportunity đang ở giai đoạn PROPOSITION | Người dùng chọn Mark as Won | Hệ thống chuyển trạng thái sang WON. |
| Opportunity đang ở giai đoạn NEW hoặc QUALIFIED | Người dùng chọn Mark as Won | Hệ thống từ chối thao tác. |
| Opportunity đang xử lý và có Lost reason ID hợp lệ | Người dùng chọn Mark as Lost | Hệ thống lưu trạng thái Lost và lý do Lost sau khi xác minh lý do tồn tại. |
| Opportunity đang xử lý nhưng chưa chọn lý do Lost | Người dùng chọn Mark as Lost | Hệ thống từ chối thao tác và yêu cầu chọn lý do Lost. |
| Lost reason ID bằng 0, số âm, True hoặc chuỗi không hợp lệ | Người dùng xác nhận Mark as Lost | Tầng service từ chối thao tác. |
| Lost reason ID là số nguyên dương nhưng không tồn tại trong danh sách lý do | Người dùng xác nhận Mark as Lost | Tầng ORM từ chối lưu bản ghi. |
| Opportunity đã WON hoặc LOST | Người dùng yêu cầu chuyển sang giai đoạn khác | Hệ thống từ chối chuyển trạng thái. |
| Opportunity đang ở trạng thái LOST và có giai đoạn trước khi đóng hợp lệ | Người dùng chọn khôi phục | Hệ thống khôi phục Opportunity về giai đoạn mở hợp lệ được chỉ định. |
| Opportunity chưa ở trạng thái LOST | Người dùng yêu cầu khôi phục | Hệ thống từ chối thao tác. |
| Người dùng muốn loại bản ghi khỏi danh sách hoạt động | Người dùng chọn Archive | Hệ thống cập nhật `active = False`, không xóa cứng dữ liệu. |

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

    J --> K{Giai đoạn tiếp theo hợp lệ?}
    K -->|Không| J
    K -->|Có| L{Kết quả xử lý?}

    L -->|Tiếp tục| J
    L -->|Won| M[Kiểm tra điều kiện đóng Won]
    M --> N[(Lưu trạng thái Won)]
    N --> R([Kết thúc])

    L -->|Lost| O[/Yêu cầu chọn lý do Lost/]
    O --> P{Đã chọn lý do Lost?}
    P -->|Không| O
    P -->|Có| Q{Lost reason ID là số nguyên dương?}
    Q -->|Không| O
    Q -->|Có| T[Kiểm tra lý do tồn tại tại tầng ORM]
    T --> U{Lý do Lost tồn tại?}
    U -->|Không| O
    U -->|Có| V[Kiểm tra điều kiện đóng Lost]
    V --> W[(Lưu trạng thái Lost và lý do)]
    W --> X{Có yêu cầu khôi phục?}

    X -->|Có| Y[Chọn giai đoạn khôi phục]
    Y --> Z{Trạng thái hiện tại là Lost và giai đoạn hợp lệ?}
    Z -->|Không| Y
    Z -->|Có| AA[Khôi phục Opportunity]
    AA --> J

    X -->|Không| AB{Có yêu cầu lưu trữ?}
    AB -->|Có| AC[Archive bản ghi - active = False]
    AB -->|Không| R
    AC --> R
```

### 8.1. Mô tả hoạt động

1. Hệ thống tiếp nhận và lưu thông tin Lead.
2. Kiểm tra điều kiện trước khi chuyển Lead thành Opportunity.
3. Opportunity được đưa vào Pipeline để theo dõi.
4. Khi cập nhật giai đoạn, hệ thống kiểm tra tính hợp lệ và không cho phép nhảy cóc hoặc chuyển ngược.
5. Nếu kết quả là Won, hệ thống kiểm tra điều kiện và lưu trạng thái Won.
6. Nếu kết quả là Lost, hệ thống yêu cầu chọn lý do Lost.
7. Hệ thống kiểm tra người dùng đã chọn lý do Lost hay chưa.
8. Tầng service kiểm tra Lost reason ID có kiểu số nguyên và giá trị dương.
9. Tầng Odoo ORM cần xác minh ID tồn tại trong danh sách lý do Lost trước khi lưu.
10. Khi có yêu cầu khôi phục, hệ thống kiểm tra trạng thái hiện tại phải là Lost và giai đoạn đích phải hợp lệ.
11. Nếu cần loại bản ghi khỏi danh sách hoạt động, hệ thống sử dụng Archive với `active = False`, không xóa cứng dữ liệu.

## 9. Data Flow Diagram – DFD Level 1

### 9.1. Thành phần dữ liệu

| Ký hiệu | Thành phần | Vai trò |
|---|---|---|
| E1 | Salesperson | Người tiếp nhận và xử lý Lead/Cơ hội. |
| E2 | Sales Manager | Người quản lý, giám sát Pipeline và kết quả xử lý. |
| P1 | Lead/Opportunity Pipeline Management | Xử lý vòng đời Lead và Opportunity. |
| P2 | Consent QT5 & Duplicate Management | Tiến trình thuộc kiến trúc tổng quan, tiếp nhận thông tin cần thiết để xử lý Consent và phát hiện trùng lặp. |
| D1 | `crm_lead` | Lưu thông tin Lead và Opportunity. |
| D3 | `crm_stage` và `crm_lost_reason` | Lưu thông tin giai đoạn Pipeline và danh sách lý do Lost. |

### 9.2. Sơ đồ DFD Level 1

```mermaid
flowchart LR
    E1["E1 - Salesperson"]
    E2["E2 - Sales Manager"]

    P1(("P1 - Lead/Opportunity Pipeline Management"))
    P2(("P2 - Consent QT5 & Duplicate Management"))

    D1[("D1 - crm_lead")]
    D3[("D3 - crm_stage & crm_lost_reason")]

    E1 -->|"Thông tin Lead / thao tác Pipeline"| P1
    P1 -->|"Kết quả xử lý / thông báo"| E1

    E2 -->|"Yêu cầu quản lý / giám sát"| P1
    P1 -->|"Thông tin Pipeline / kết quả"| E2

    D1 -->|"Thông tin Lead và Opportunity"| P1
    D3 -->|"Thông tin giai đoạn và lý do Lost"| P1

    P1 -->|"Tạo / cập nhật Lead và Opportunity"| D1
    P1 -->|"Thông tin Lead và liên hệ cần kiểm tra"| P2
```
![Uploading image.png…]()

### 9.3. Mô tả luồng dữ liệu

- Salesperson gửi thông tin Lead và thao tác xử lý đến P1.
- Sales Manager gửi yêu cầu quản lý, giám sát Pipeline đến P1 và nhận kết quả xử lý.
- P1 đọc dữ liệu Lead/Opportunity từ D1 (`crm_lead`) và cập nhật dữ liệu sau khi xử lý.
- P1 đọc thông tin giai đoạn Pipeline và danh sách lý do Lost từ D3 (`crm_stage` và `crm_lost_reason`).
- Khi người dùng đóng Opportunity Lost, P1 sử dụng thông tin lý do Lost trong D3 để kiểm tra dữ liệu đầu vào.
- P1 chuyển thông tin Lead và thông tin liên hệ cần thiết sang P2 để phục vụ kiểm tra Consent theo QT5 và phát hiện dữ liệu trùng lặp theo kiến trúc tổng quan của nhóm.
- P1 trả kết quả xử lý cho Salesperson và Sales Manager.

**Lưu ý:** P2 là tiến trình P2 trong kiến trúc tổng quan của nhóm, thuộc phạm vi Consent QT5 và Duplicate Management. Luồng P1 → P2 thể hiện việc chuyển thông tin cần thiết giữa các tiến trình, không có nghĩa P2 là bảng dữ liệu trong cơ sở dữ liệu. DFD Flow 1 sử dụng thống nhất D1 và D3 theo quy ước của tài liệu `00-tong-quan-usecase-erd.md`.

## 10. Sơ đồ lớp (Class Diagram)

### 10.1. Sơ đồ lớp

```mermaid
classDiagram
    class LeadStageCode {
        <<enumeration>>
        NEW = "new"
        QUALIFIED = "qualified"
        PROPOSITION = "proposition"
        WON = "won"
        LOST = "lost"
    }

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
        +mark_won(current_stage) LeadStageCode
        +mark_lost(current_stage, lost_reason_id) LeadStageCode
        +restore(current_stage, previous_stage) LeadStageCode
        +can_hard_delete() bool
    }

    BaseStagePolicy <|-- StandardPipelinePolicy
    StandardPipelinePolicy <|-- ClosedLostPolicy

    StandardPipelinePolicy ..> LeadStageCode : uses
    ClosedLostPolicy ..> LeadStageCode : uses
```

### 10.2. Mô tả các lớp và thành phần

| Lớp / Thành phần | Vai trò |
|---|---|
| `BaseStagePolicy` | Lớp trừu tượng định nghĩa phương thức kiểm tra chuyển giai đoạn và phương thức xác thực chuyển giai đoạn. |
| `StandardPipelinePolicy` | Kế thừa `BaseStagePolicy`, kiểm tra việc chuyển đổi giữa các giai đoạn thông thường theo đúng thứ tự Pipeline. |
| `ClosedLostPolicy` | Kế thừa `StandardPipelinePolicy`, xử lý nghiệp vụ đóng Won, đóng Lost, khôi phục Opportunity và kiểm tra quy tắc không xóa cứng. |
| `LeadStageCode` | Enum dùng chung để thống nhất mã các giai đoạn Lead/Opportunity trong toàn bộ dự án. |
| `STAGE_ORDER` | Hằng số cấp module xác định thứ tự ba giai đoạn mở NEW, QUALIFIED và PROPOSITION. |
| `normalize_stage()` | Hàm cấp module chuyển giá trị đầu vào thành `LeadStageCode`; trả về `None` nếu giá trị không hợp lệ. |

### 10.3. Mô tả phương thức

| Phương thức | Kiểu dữ liệu đầu vào | Kiểu dữ liệu trả về | Chức năng |
|---|---|---|---|
| `can_transition()` | `current_stage`, `target_stage` | `bool` | Kiểm tra khả năng chuyển từ giai đoạn hiện tại sang giai đoạn đích. |
| `validate_transition()` | `current_stage`, `target_stage` | `bool` | Kiểm tra chuyển giai đoạn và phát sinh `ValueError` nếu không hợp lệ. |
| `mark_won()` | `current_stage` | `LeadStageCode` | Đóng Opportunity ở trạng thái Won khi đang thuộc giai đoạn Proposition. |
| `mark_lost()` | `current_stage`, `lost_reason_id: int` | `LeadStageCode` | Đóng Opportunity ở trạng thái Lost khi Lost reason ID có kiểu số nguyên và giá trị dương. Việc xác minh ID tồn tại thuộc trách nhiệm tầng ORM. |
| `restore()` | `current_stage`, `previous_stage` | `LeadStageCode` | Chỉ cho phép khôi phục khi trạng thái hiện tại là Lost và giai đoạn trước đó thuộc nhóm giai đoạn mở hợp lệ. |
| `can_hard_delete()` | Không có | `bool` | Trả về `False`, thể hiện quy tắc nghiệp vụ không cho phép xóa cứng. |
| `normalize_stage()` | `stage` | `LeadStageCode` hoặc `None` | Chuẩn hóa giá trị đầu vào thành Enum dùng chung; trả về `None` nếu không hợp lệ. |

**Lưu ý:**

- `normalize_stage()` là hàm cấp module, không phải phương thức của một lớp.
- `STAGE_ORDER` là hằng số cấp module.
- `ClosedLostPolicy` kế thừa `StandardPipelinePolicy`.
- `restore()` nhận hai tham số `current_stage` và `previous_stage`, khớp với chữ ký hàm trong code.
- `can_hard_delete()` chỉ là helper của tầng service; việc ngăn chặn thực tế thao tác ORM `unlink()` cần được triển khai hoặc kiểm soát tại tầng Odoo model.
- Sơ đồ lớp mô tả các lớp và quan hệ kế thừa trong `services/flow1_pipeline.py`, cùng Enum dùng chung trong `services/constants.py`.

## 11. ERD – Entity Relationship Diagram

```mermaid
erDiagram
    CRM_LEAD {
        int id PK
        string name
        string type
        string contact_name
        string email_from
        string phone
        decimal expected_revenue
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

### 11.1. Mô tả các trường dữ liệu

| Trường | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|
| `id` | Integer | Khóa chính của Lead/Opportunity. |
| `name` | String | Tên Lead hoặc tên cơ hội. |
| `type` | Selection/String | Phân biệt loại bản ghi Lead hoặc Opportunity theo cấu hình Odoo. |
| `contact_name` | String | Tên người liên hệ. |
| `email_from` | String | Địa chỉ email liên hệ. |
| `phone` | String | Số điện thoại liên hệ. |
| `expected_revenue` | Decimal/Monetary | Giá trị doanh thu dự kiến của cơ hội. |
| `partner_id` | Integer/Foreign Key | Tham chiếu đến đối tác liên quan trong `res_partner`. |
| `stage_id` | Integer/Foreign Key | Tham chiếu đến giai đoạn xử lý trong `crm_stage`. |
| `user_id` | Integer/Foreign Key | Nhân viên phụ trách Lead/Opportunity. |
| `lost_reason_id` | Integer/Foreign Key | Tham chiếu đến lý do Lost được chọn khi đóng cơ hội Thua. |
| `active` | Boolean | Xác định bản ghi đang hoạt động hay đã được lưu trữ. |
| `create_date` | Datetime | Thời điểm tạo bản ghi. |
| `write_date` | Datetime | Thời điểm cập nhật bản ghi gần nhất. |

### 11.2. Quy tắc dữ liệu

- `stage_id` liên kết đến giai đoạn xử lý trong `crm_stage`.
- `lost_reason_id` liên kết đến danh sách lý do Lost trong `crm_lost_reason`.
- Khi bản ghi được đóng Lost, `lost_reason_id` bắt buộc phải có giá trị hợp lệ.
- Ở tầng service, Lost reason ID phải có kiểu số nguyên và giá trị dương.
- Tại tầng Odoo ORM, cần xác minh ID tham chiếu đến một lý do Lost tồn tại trong database trước khi lưu bản ghi.
- Khi bản ghi chưa ở trạng thái Lost, trường `lost_reason_id` có thể chưa có giá trị.
- Trường `type` phân biệt Lead và Opportunity theo cấu hình Odoo CRM.
- Trường `expected_revenue` lưu doanh thu dự kiến của Opportunity.
- Trường `active` được sử dụng để lưu trữ bản ghi. Khi Archive, hệ thống cập nhật `active = False`.
- Không thực hiện xóa cứng Lead/Opportunity khỏi cơ sở dữ liệu theo quy tắc nghiệp vụ của Flow 1.

**Lưu ý:** ERD trên là mô hình dữ liệu phục vụ thiết kế nghiệp vụ, sử dụng các trường tiêu biểu của Odoo CRM và có bổ sung trường cần thiết để mô tả Flow 1. Cần đối chiếu với schema thực tế Odoo 19.0 trước khi xem đây là sơ đồ database triển khai chính thức.

## 12. Enum và Constants

### 12.1. LeadStageCode dùng chung

Flow 1 sử dụng Enum `LeadStageCode` được khai báo trong file `services/constants.py` của module `erp_crm_student`.

```python
class LeadStageCode(str, Enum):
    NEW = "new"
    QUALIFIED = "qualified"
    PROPOSITION = "proposition"
    WON = "won"
    LOST = "lost"
```

| Constant | Giá trị | Ý nghĩa |
|---|---|---|
| `NEW` | `"new"` | Lead mới tiếp nhận. |
| `QUALIFIED` | `"qualified"` | Lead đã được đánh giá đủ điều kiện. |
| `PROPOSITION` | `"proposition"` | Cơ hội đang ở giai đoạn đề xuất. |
| `WON` | `"won"` | Cơ hội thành công. |
| `LOST` | `"lost"` | Cơ hội thất bại. |

### 12.2. Quy tắc sử dụng trạng thái

- **NEW:** Trạng thái tiếp nhận ban đầu.
- **QUALIFIED:** Trạng thái Lead đã đủ điều kiện xử lý tiếp.
- **PROPOSITION:** Trạng thái cơ hội đang trong giai đoạn đề xuất.
- **WON:** Trạng thái cơ hội đã đóng thành công.
- **LOST:** Trạng thái cơ hội đã đóng thất bại.

### 12.3. Nguyên tắc đồng bộ

- Sử dụng thống nhất Enum `LeadStageCode` từ `services/constants.py`.
- Không tự định nghĩa Enum `OpportunityStatus` riêng trong Flow 1.
- Các module và Unit Test phải sử dụng cùng một bộ giá trị trạng thái.
- Khi thay đổi giá trị Enum dùng chung, các Flow liên quan cần được kiểm tra tương thích.
- `STAGE_ORDER` trong `flow1_pipeline.py` chỉ quy định thứ tự của ba giai đoạn mở NEW, QUALIFIED và PROPOSITION; WON và LOST là trạng thái đóng.
- Các nhãn giai đoạn hiển thị trên giao diện Odoo có thể khác tên Enum nội bộ; cần ánh xạ thống nhất khi tích hợp.

## 13. Kiểm thử Unit Test Flow 1

### 13.1. Mục tiêu kiểm thử

Unit Test được xây dựng nhằm kiểm tra các quy tắc xử lý chính của Flow 1, bao gồm:

- Chuyển giai đoạn Pipeline đúng thứ tự.
- Không cho phép chuyển ngược hoặc chuyển cùng giai đoạn.
- Kiểm tra điều kiện đóng Won.
- Bắt buộc có Lost reason ID hợp lệ khi đóng Lost.
- Không cho phép chuyển tiếp từ trạng thái đã đóng.
- Kiểm tra điều kiện khôi phục Opportunity.
- Kiểm tra quy tắc không cho phép xóa cứng.

### 13.2. Bảng ánh xạ quy tắc nghiệp vụ và Unit Test

| Quy tắc nghiệp vụ | Thành phần code | Unit Test tương ứng |
|---|---|---|
| Chỉ cho phép chuyển sang giai đoạn kế tiếp | `StandardPipelinePolicy.can_transition()` | `test_new_to_qualified_is_allowed`, `test_qualified_to_proposition_is_allowed` |
| Không cho phép nhảy cóc, chuyển ngược hoặc chuyển cùng giai đoạn | `StandardPipelinePolicy.can_transition()` | `test_new_to_proposition_is_blocked`, `test_backward_transition_is_blocked`, `test_same_stage_transition_is_blocked` |
| Không chấp nhận giai đoạn không hợp lệ | `normalize_stage()`, `StandardPipelinePolicy.can_transition()` | `test_invalid_stage_is_blocked` |
| Chuyển giai đoạn không hợp lệ phải phát sinh lỗi | `BaseStagePolicy.validate_transition()` | `test_validate_invalid_transition_raises_error` |
| Chỉ đóng Won từ Proposition | `ClosedLostPolicy.mark_won()` | `test_mark_won_from_proposition`, `test_mark_won_from_invalid_stages_is_rejected` |
| Đóng Lost phải có Lost reason ID hợp lệ | `ClosedLostPolicy.mark_lost()` | `test_mark_lost_with_reason`, `test_mark_lost_without_reason_is_rejected`, `test_mark_lost_with_invalid_reason_is_rejected` |
| Được đóng Lost từ các giai đoạn mở hợp lệ | `ClosedLostPolicy.mark_lost()` | `test_mark_lost_from_new_is_allowed`, `test_mark_lost_from_proposition_is_allowed` |
| Không được đóng Lost từ trạng thái Won hoặc trạng thái không hợp lệ | `ClosedLostPolicy.mark_lost()` | `test_mark_lost_from_won_is_rejected`, `test_mark_lost_from_invalid_stage_is_rejected` |
| Không chuyển tiếp từ trạng thái đã đóng | `ClosedLostPolicy.can_transition()` | `test_won_cannot_transition_to_new`, `test_lost_cannot_transition_to_new` |
| Kiểm tra các chuyển trạng thái hợp lệ của ClosedLostPolicy | `ClosedLostPolicy.can_transition()` | `test_closed_lost_policy_valid_transitions` |
| Kiểm tra các chuyển trạng thái không hợp lệ của ClosedLostPolicy | `ClosedLostPolicy.can_transition()` | `test_closed_lost_policy_invalid_transitions` |
| Chỉ khôi phục từ trạng thái Lost về giai đoạn mở hợp lệ | `ClosedLostPolicy.restore()` | `test_restore_to_valid_stage`, `test_restore_from_non_lost_stage_is_rejected` |
| Không chấp nhận dữ liệu khôi phục không hợp lệ | `ClosedLostPolicy.restore()` | `test_restore_with_none_current_stage_is_rejected`, `test_restore_with_none_previous_stage_is_rejected`, `test_restore_with_invalid_previous_stage_is_rejected`, `test_restore_with_invalid_current_stage_is_rejected` |
| Không cho phép xóa cứng | `ClosedLostPolicy.can_hard_delete()` | `test_hard_delete_is_not_allowed` |
| Kiểm tra thứ tự các giai đoạn mở | `STAGE_ORDER` | `test_stage_order_contains_three_open_stages` |

### 13.3. Kết quả kiểm thử

Kết quả chạy kiểm thử được ghi nhận từ môi trường Python của dự án:

| Phạm vi kiểm thử | Số test đã chạy | Kết quả |
|---|---:|---|
| Riêng Flow 1 | 28 | PASS |
| Toàn bộ thư mục `tests_unit` của module | 40 | PASS |

- Flow 1: 28 test đã chạy thành công.
- Toàn bộ module: 40 test đã chạy thành công.
- Không ghi nhận test thất bại trong hai lần chạy được báo cáo.

**Lệnh kiểm thử riêng Flow 1:**

```powershell
$env:PYTHONPATH = ".\addons\erp_crm_student"
python -m unittest discover -s addons/erp_crm_student/tests_unit -p "test_flow1_pipeline.py" -v
```

**Lệnh kiểm thử toàn bộ module:**

```powershell
python -m unittest discover -s addons/erp_crm_student/tests_unit -v
```

Các kiểm thử tập trung vào lớp xử lý nghiệp vụ Python trong `services/`, chưa thay thế kiểm thử tích hợp trực tiếp với Odoo ORM, database PostgreSQL và giao diện CRM. Việc xác minh Lost reason ID tồn tại trong database, kiểm soát quyền truy cập và chặn thao tác ORM `unlink()` cần được kiểm thử bổ sung khi triển khai ở tầng Odoo model.

## 14. Kết luận

Flow 1 xác định quy trình quản lý vòng đời Lead/Opportunity trong Odoo CRM từ giai đoạn tiếp nhận, đánh giá, chuyển đổi đến khi đóng cơ hội với kết quả Won hoặc Lost.

Thông qua việc xác định điều kiện xử lý, luồng dữ liệu, các lớp nghiệp vụ, mô hình quan hệ dữ liệu và bảng ánh xạ Unit Test, tài liệu làm rõ trách nhiệm của từng thành phần trong hệ thống.

Phần xử lý nghiệp vụ sử dụng Enum `LeadStageCode` dùng chung, kiểm soát thứ tự chuyển giai đoạn, bắt buộc ghi nhận lý do Lost hợp lệ, kiểm tra điều kiện khôi phục và quy định lưu trữ bản ghi bằng Archive thay vì xóa cứng.
