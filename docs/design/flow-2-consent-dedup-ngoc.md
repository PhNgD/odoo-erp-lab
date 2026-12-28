# Flow 2 (P2) — Kiểm soát Consent (QT5) và phát hiện lead trùng (CRM-AI-02)

- **Phụ trách:** Như Ngọc (`KAN-14`) | **Nền tảng:** Odoo 19.0 + PostgreSQL 15
- **File:** `utils/normalizers.py`, `services/flow2_dedup.py`, `tests_unit/test_flow2_dedup.py`

## 1. Requirement chi tiết

**Chuẩn hóa**

| Trường | Quy tắc |
|---|---|
| SĐT | Bỏ khoảng trắng, `.`, `-`, ngoặc; `+84`/`(+84)`/`84`/`840…` (12 số)/`0084` thành `0`; `+` chỉ được ở đầu; `000…` (số giả KAN-10) giữ nguyên; có chữ cái hoặc độ dài ngoài 9–15 thì bỏ (`None`) |
| Email | Cắt khoảng trắng hai đầu, viết thường; sai định dạng thì `None` |
| Tên | Bỏ dấu tiếng Việt (kể cả `đ`), viết thường, gộp khoảng trắng |

Giá trị `None` không bao giờ được coi là trùng nhau.

**Consent (QT5):** chỉ xử lý khi `consent_granted` đúng bằng `True`. Lead nguồn thiếu consent thì chặn toàn bộ; ứng viên thiếu consent thì bị loại khỏi đối chiếu.

**Phát hiện trùng**

- Chính xác: trùng email hoặc SĐT sau chuẩn hóa, điểm `1.0`.
- Mờ: tên giống (Jaro-Winkler ≥ `0.90`) **và** liên hệ gần giống ≥ `0.85` (SĐT sai 1 số / đảo 2 số kề, hoặc **cùng domain** và phần trước `@` gần giống). Điểm = `0.6 × tên + 0.4 × liên hệ`. Ngưỡng là **baseline Leader chốt tạm**, sẽ tune lại khi có tập nhãn.
- Chỉ trùng tên thì không cảnh báo. Không tự gộp.

**Xử lý cảnh báo:** `pending` → `merged` (chỉ Manager) hoặc `ignored` (bắt buộc ghi lý do, `resolution_note`). Trạng thái đã xử lý không đổi nữa. Cặp đã có cảnh báo (kể cả `ignored`) không tạo lại.

**Nghiệm thu (Given – When – Then)**

- *Given* hai lead có consent, SĐT `+84 900-000-001` và `0900000001` → *When* so chính xác → *Then* một cảnh báo `pending`.
- *Given* lead nguồn chưa consent → *When* kiểm tra trùng → *Then* `blocked = True`, không cảnh báo, không ghi khóa chuẩn hóa.

## 2. Use Case

```mermaid
flowchart LR
    SP["Actor: Nhân viên kinh doanh"]
    MG["Actor: Quản lý CRM"]
    subgraph P2["Flow 2 (P2)"]
        U1(["Ghi nhận consent"])
        U2(["Kiểm tra lead trùng"])
        U3(["Xem cảnh báo trùng"])
        U4(["Bỏ qua cảnh báo, ghi lý do"])
        U5(["Duyệt gộp"])
        U0(["Kiểm tra consent QT5"])
    end
    SP --- U1
    SP --- U2
    SP --- U3
    SP --- U4
    MG --- U3
    MG --- U4
    MG --- U5
    U2 -.->|include| U0
```

### Đặc tả

| Mục | Nội dung |
|---|---|
| Description | Kiểm tra consent và cảnh báo lead nghi trùng. |
| Main Flow | 1. Nhận lead. 2. Kiểm tra consent. 3. Chuẩn hóa. 4. So chính xác rồi so mờ. 5. Ghi cảnh báo `pending`. 6. Người có quyền gộp hoặc bỏ qua. |
| Alternative/Exception Flow | Thiếu consent: chặn. Không trùng: chỉ cập nhật khóa chuẩn hóa. Tự so hoặc cặp đã có: bỏ qua. `lead_id` sai: `DedupError`. |
| Special Requirements | Không tự gộp/xóa; chỉ Manager duyệt gộp; kiểm tra quyền ở máy chủ. |
| Pre-conditions | Lead đã tồn tại; trạng thái consent đã được lưu. |
| Post-conditions | Có 0..n cảnh báo trong D4; D1 có `phone_norm`, `email_norm` (nếu có consent). |
| Extension Points | Lead hợp lệ chuyển sang chấm điểm (Flow 3). |

## 3. Activity Diagram

```mermaid
flowchart TD
    S([Nhận lead]) --> C{consent_granted = True?}
    C -- Không --> B[Chặn theo QT5] --> E([Kết thúc])
    C -- Có --> N[Chuẩn hóa, cập nhật khóa vào D1]
    N --> L{Còn ứng viên?}
    L -- Không --> R{Có cảnh báo mới?}
    R -- Không --> OK[Không trùng] --> E
    R -- Có --> W[Ghi D4 trạng thái pending] --> H{Quyết định}
    H -- Gộp --> Q{Người dùng là Manager?}
    Q -- Có --> M[merged] --> E
    Q -- Không --> D[Từ chối, giữ pending] --> E
    H -- Bỏ qua --> G{Có ghi lý do?}
    G -- Có --> I[ignored] --> E
    G -- Không --> D
    H -- Chưa xử lý --> P[Giữ pending] --> E
    L -- Có --> SELF{source_lead_id = matched_lead_id,<br/>cặp đã có, hoặc ứng viên thiếu consent?}
    SELF -- Có --> L
    SELF -- Không --> X{Trùng email/SĐT?}
    X -- Có --> A1[Cảnh báo chính xác] --> L
    X -- Không --> F{Tên và liên hệ gần giống?}
    F -- Có --> A2[Cảnh báo mờ] --> L
    F -- Không --> L
```

## 4. DFD Level 1 của P2

```mermaid
flowchart LR
    U[Nhân viên kinh doanh]
    MG[Quản lý CRM]
    P21((2.1 Kiểm tra consent))
    P22((2.2 Chuẩn hóa))
    P23((2.3 So trùng))
    P24((2.4 Xử lý cảnh báo))
    D1[(D1: crm_lead)]
    D2[(D2: res_partner & erp_consent_log)]
    D4[(D4: erp_duplicate_alert)]

    U -->|Lead, đồng ý/từ chối| P21
    D2 -->|Trạng thái consent| P21
    P21 -->|Bằng chứng consent| D2
    P21 -->|Thông báo bị chặn| U
    P21 -->|Lead được phép| P22
    P22 -->|phone_norm, email_norm| D1
    P22 -->|Khóa đã chuẩn hóa| P23
    D1 -->|Ứng viên| P23
    D4 -->|Cặp đã có| P23
    P23 -->|Cảnh báo pending| D4
    D4 -->|Cảnh báo chờ xử lý| P24
    MG -->|Gộp / bỏ qua + lý do| P24
    U -->|Bỏ qua + lý do| P24
    D1 -->|Hai hồ sơ để xem trước| P24
    P24 -->|merged / ignored| D4
    P24 -->|Kết quả| MG
    P24 -->|Kết quả| U
    P24 -->|Khi merged: chuyển liên kết, không xóa| D1
    P1((P1: Pipeline)) -->|Thông tin liên hệ| P21
```

## 5. UML Class

```mermaid
classDiagram
    class LeadRecord {
        <<frozen>>
        +int lead_id
        +str name
        +str phone
        +str email
        +bool consent_granted
    }
    class DuplicateAlert {
        <<frozen>>
        +int source_lead_id
        +int matched_lead_id
        +float similarity_score
        +str match_rule
        +DuplicateStatus status
        +str resolution_note
        +__post_init__()
    }
    class DedupResult {
        <<frozen>>
        +bool blocked
        +tuple alerts
        +str reason
    }
    class BaseDuplicateMatcher {
        <<abstract>>
        +find_matches(source, candidates) DedupResult
        -_validate(lead)
        #_compare(a, b)*
    }
    class ExactDuplicateMatcher {
        #_compare(a, b)
    }
    class FuzzyDuplicateMatcher {
        -float _name_min
        -float _contact_min
        +__init__(name_min, contact_min)
        #_compare(a, b)
    }
    class flow2_dedup {
        <<module>>
        +jaro_winkler(a, b) float
        +resolve_alert(alert, new_status, role, note) DuplicateAlert
    }
    class DuplicateStatus {
        <<enumeration>>
        PENDING
        MERGED
        IGNORED
    }
    class UserRoleScope {
        <<enumeration>>
        SALESPERSON
        MANAGER
    }
    class DedupError {
        <<exception>>
    }
    ValueError <|-- DedupError
    BaseDuplicateMatcher <|-- ExactDuplicateMatcher
    BaseDuplicateMatcher <|-- FuzzyDuplicateMatcher
    BaseDuplicateMatcher ..> LeadRecord
    BaseDuplicateMatcher ..> DedupResult
    BaseDuplicateMatcher ..> DedupError
    DedupResult o-- DuplicateAlert
    DuplicateAlert --> DuplicateStatus
    DuplicateAlert ..> DedupError
    flow2_dedup ..> DuplicateAlert
    flow2_dedup ..> UserRoleScope
    flow2_dedup ..> DedupError
```

## 6. ERD và ràng buộc

```mermaid
erDiagram
    CRM_LEAD ||--o{ ERP_DUPLICATE_ALERT : source_lead_id
    CRM_LEAD ||--o{ ERP_DUPLICATE_ALERT : matched_lead_id
    CRM_LEAD ||--o{ ERP_CONSENT_LOG : lead_id
    RES_PARTNER |o--o{ ERP_CONSENT_LOG : partner_id
    CRM_LEAD {
        int id PK
        string phone_norm
        string email_norm
        bool consent_granted
    }
    ERP_DUPLICATE_ALERT {
        int id PK
        int source_lead_id FK
        int matched_lead_id FK
        float similarity_score
        string match_rule
        string status
        string resolution_note
    }
    ERP_CONSENT_LOG {
        int id PK
        int lead_id FK
        int partner_id FK
        bool granted
        string channel
        datetime recorded_at
    }
```

Ràng buộc thiết kế (sẽ cài ở tầng `models/`):

```sql
CHECK (source_lead_id <> matched_lead_id);
-- UNIQUE cho cặp, tính cả chiều ngược (1,2) và (2,1)
CREATE UNIQUE INDEX erp_duplicate_alert_pair_uniq ON erp_duplicate_alert
  (LEAST(source_lead_id, matched_lead_id), GREATEST(source_lead_id, matched_lead_id));
```

## 7. Phạm vi chưa làm

Tầng `models/` (Odoo ORM), ghi D1/D2/D4 thật, lọc cặp đã có và kiểm tra quyền phía máy chủ sẽ làm ở bước tích hợp. Ngưỡng so mờ chưa được đánh giá trên tập dữ liệu có nhãn.

Người duyệt và thời điểm duyệt (KAN-11) sẽ lấy từ tầng `models/`. Cách chọn hồ sơ chính khi gộp còn chờ Leader xác nhận.

## 8. Ba ca khó (KAN-10 / KAN-11)

| Ca | Cách xử lý hiện tại | Giới hạn |
|---|---|---|
| Email dùng chung (`info@`, `sales@`) | Tạo cảnh báo `exact_email` ở `pending`, không tự gộp; người duyệt bỏ qua kèm lý do | Điểm vẫn là `1.0`, chưa nhận diện hộp thư chung |
| Đổi SĐT | Email còn trùng thì so chính xác bắt được; email chỉ sai nhẹ, cùng domain, tên giống thì so mờ bắt được | Đổi cả SĐT và email thì không phát hiện được (chưa dùng trường công ty) |
| Khác người cùng công ty / công ty con | Trùng tên hoặc cùng domain đơn thuần không đủ; không tự gộp | Phần trước `@` gần giống trên cùng domain (`an.nguyen1` / `an.nguyen2`) vẫn có thể bị cảnh báo, người duyệt quyết định |

## 9. Ánh xạ unit test (`tests_unit/test_flow2_dedup.py`)

| Yêu cầu | Test |
|---|---|
| Chuẩn hóa SĐT | `test_phone_dirty_formats`, `test_phone_plus_position_and_vn_prefix`, `test_phone_fake_000_prefix_is_kept` |
| Chuẩn hóa email, tên | `test_email_case_and_spaces`, `test_vietnamese_name_accents_and_unicode_forms` |
| So chính xác | `test_exact_match`, `test_missing_values_do_not_match` |
| So mờ | `test_fuzzy_match_with_and_without_accents`, `test_fuzzy_adjacent_digit_swap`, `test_email_local_part_needs_same_domain`, `test_fuzzy_skips_exact_pairs`, `test_same_name_different_contact_is_not_duplicate` |
| Ngưỡng và dữ liệu sai | `test_invalid_thresholds`, `test_alert_guards`, `test_lead_id_must_be_positive` |
| Consent, tự so, thứ tự | `test_consent_false_blocks_source_and_skips_candidate`, `test_self_comparison_is_blocked`, `test_alerts_sorted_by_score_then_id` |
| Xử lý cảnh báo, phân quyền | `test_resolve_alert_rules`, `test_resolve_to_pending_is_rejected`, `test_salesperson_ignore_requires_note` |
