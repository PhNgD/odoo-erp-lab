# Thiết kế Flow 5 – Báo cáo KPI, Đối chiếu AI & Phân quyền (`KAN-16`)

- **Phụ trách:** Hồng Ân Nguyễn (`KAN-16`) | **Nền tảng:** Odoo 19.0 + PostgreSQL 15
- **File:** `addons/erp_crm_student/services/flow5_reporting.py`, `addons/erp_crm_student/tests_unit/test_flow5_reporting.py`

## 1. Requirement chi tiết

Flow 5 cung cấp các lớp sinh báo cáo OOP phục vụ phân tích hiệu suất kinh doanh, lý do mất cơ hội và độ khớp của nhãn ưu tiên AI (`CRM-AI-01`) so với kết quả chốt thực tế:

- **`PipelineFunnelReport`:** Thống kê số lượng cơ hội theo 5 giai đoạn `LeadStageCode` (`new`, `qualified`, `proposition`, `won`, `lost`), số lượng thắng (`won_count`), doanh thu thắng (`total_won_revenue`) và tỷ lệ thắng: `win_rate = round((won / total) * 100.0, 2)` nếu `total > 0` else `0.0` *(mẫu số `total = sum(counts.values())`, bỏ qua stage lạ)*.
- **`LostReasonReport`:** Thống kê số lượng và tỷ trọng `share_pct = round((count / total_lost) * 100.0, 2)` cho các bản ghi `lost`. Lý do `None` hoặc chuỗi rỗng/chỉ có khoảng trắng được gom vào `"Unspecified"`.
- **`AICalibrationReport`:** Tính ma trận nhầm lẫn (`tp`, `fp`, `tn`, `fn`), `accuracy`, `precision`, `recall` (đơn vị %, làm tròn 2 chữ số, trả `0.0` khi mẫu số = 0) trên các bản ghi đã đóng (`won`/`lost`) có nhãn `ai_priority` hợp lệ (`PriorityTier` / `"low"|"medium"|"high"` hoặc tương thích ngược số nguyên `1|2|3`). Bản ghi thiếu/sai nhãn bị bỏ qua.

### Hợp đồng vào – ra (`ReportFilter` & kết quả báo cáo)

| Tham số (`ReportFilter`) | Kiểu dữ liệu | Bắt buộc / Mặc định | Ràng buộc |
|---|---|---|---|
| `date_from`, `date_to` | `date \| datetime \| str \| None` | `None` | Chuỗi định dạng `YYYY-MM-DD`; nếu có đủ cả hai thì `date_from <= date_to` |
| `user_id` | `int \| None` | `None` | Số nguyên dương (loại `bool`); bắt buộc khác `None` với `salesperson` |
| `role` | `UserRoleScope \| str` | `"salesperson"` | Chỉ nhận `"salesperson"` hoặc `"manager"` |
| `team_id`, `requested_user_id` | `int \| None` | `None` | Số nguyên dương (loại `bool`) |
| `scope_all_team` | `bool` | `False` | `salesperson` không được bật `True` |

**Quy tắc phân quyền:**
- `salesperson`: chỉ xem dữ liệu có `rec["user_id"] == f.user_id`; cấm `scope_all_team=True`, cấm `requested_user_id != user_id`, cấm `user_id=None` → ném `PermissionError`.
- `manager`: áp dụng đồng thời mọi điều kiện `team_id` và `requested_user_id` được truyền; nếu không truyền cả hai và `scope_all_team=True` thì xem toàn bộ; ngược lại chỉ xem bản ghi của chính `user_id`.

### Tiêu chí nghiệm thu (Given – When – Then)

- *Given* danh sách bản ghi rỗng → *When* sinh 3 loại báo cáo → *Then* trả về `total=0` / `total_lost=0`, toàn bộ chỉ số % bằng `0.0`, không phát sinh lỗi chia cho 0.
- *Given* `role="salesperson"` với `scope_all_team=True` hoặc `requested_user_id` khác `user_id` → *When* khởi tạo báo cáo → *Then* ném `PermissionError`.
- *Given* `date_from > date_to` hoặc chuỗi ngày sai định dạng → *When* gọi `validate()` → *Then* ném `ValueError`.
- *Given* bản ghi `won`/`lost` có `ai_priority` thiếu hoặc `"urgent"` → *When* chạy `AICalibrationReport` → *Then* bỏ qua bản ghi đó, không ép ngầm về `"low"`.

## 2. Use Case

```mermaid
flowchart LR
    SP["Actor: Salesperson"]
    MG["Actor: Sales Manager"]
    subgraph P5["Flow 5 (P5) - Báo cáo & Phân quyền"]
        UC1(["Xem báo cáo cá nhân"])
        UC2(["Xem báo cáo đội / toàn bộ"])
        UC3(["Sinh Pipeline Funnel"])
        UC4(["Sinh Lost Reason"])
        UC5(["Sinh AI Calibration"])
        UC6(["Kiểm tra lọc & phân quyền"])
    end
    SP --- UC1
    MG --- UC1
    MG --- UC2
    UC1 -.->|"<<include>>"| UC3
    UC1 -.->|"<<include>>"| UC4
    UC1 -.->|"<<include>>"| UC5
    UC2 -.->|"<<include>>"| UC3
    UC2 -.->|"<<include>>"| UC4
    UC2 -.->|"<<include>>"| UC5
    UC3 -.->|"<<include>>"| UC6
    UC4 -.->|"<<include>>"| UC6
    UC5 -.->|"<<include>>"| UC6
```

### Đặc tả Use Case (7 dòng)

| Mục | Nội dung |
|---|---|
| Description | Tổng hợp báo cáo KPI phễu cơ hội, lý do mất và hiệu chuẩn AI theo bộ lọc ngày, đội và phạm vi quyền. |
| Main Flow | 1. Người dùng chọn loại báo cáo và bộ lọc (`ReportFilter`). 2. Hệ thống kiểm tra hợp lệ tham số (`validate()`). 3. Hệ thống kiểm tra quyền truy cập (`_validate_access()`). 4. Hệ thống lọc bản ghi (`_filter_records()`). 5. Tính chỉ số theo loại báo cáo và trả dictionary kết quả. |
| Alternative/Exception Flow | `date_from > date_to`, ngày/role/ID sai → `ValueError`. `salesperson` thiếu `user_id`, bật `scope_all_team` hoặc hỏi người khác → `PermissionError`. Tập rỗng → trả kết quả 0, tỷ lệ `0.0`. `ai_priority` không hợp lệ → bỏ qua bản ghi. |
| Special Requirements | Kiểm tra quyền ở máy chủ/service; không chia cho 0; tách `.value` Enum an toàn trên Python 3.11+. |
| Pre-conditions | Đã có bản ghi dữ liệu Lead/Cơ hội (hoặc tập rỗng) và thông tin vai trò, `user_id`/`team_id` người dùng. |
| Post-conditions | Trả dictionary báo cáo đúng schema; ở tầng Odoo tích hợp sẽ lưu bản chụp vào `erp_report_snapshot` (D8). |
| Extension Points | Mở rộng lưu snapshot JSON, xuất PDF/CSV hoặc thêm loại báo cáo mới kế thừa `BaseReportGenerator`. |

## 3. Activity / Flowchart

```mermaid
flowchart TD
    S(["Bắt đầu"]) --> I[/"Nhận ReportFilter & records"/]
    I --> V{"validate(): ngày, ID, role hợp lệ?"}
    V -- Không --> E1["Ném ValueError"] --> KT(["Kết thúc"])
    V -- Có --> A{"Quyền truy cập hợp lệ?"}
    A -- Không --> E2["Ném PermissionError"] --> KT
    A -- Có --> F["Lọc theo stage, khoảng ngày, user/team"]
    F --> C{"Có bản ghi phù hợp?"}
    C -- Không --> Z["Trả số lượng = 0, tỷ lệ = 0.0"] --> KT
    C -- Có --> T{"Loại báo cáo"}
    T -- Funnel --> R1["Đếm 5 stage, tổng doanh thu won, tính win_rate"] --> KT
    T -- Lost Reason --> R2["Gom lý do mất, trống → Unspecified, tính share_pct"] --> KT
    T -- AI Calibration --> R3["Bỏ qua nhãn AI sai, tính TP/FP/TN/FN, acc/prec/rec"] --> KT
```

## 4. DFD riêng tiến trình P5

```mermaid
flowchart LR
    SP[Salesperson]
    MG[Sales Manager]
    P5(("P5: Báo cáo KPI &<br/>Đối chiếu AI"))
    D1[("D1: crm_lead")]
    D4[("D4: erp_duplicate_alert")]
    D5[("D5: erp_lead_score_log")]
    D6[("D6: mail_activity")]
    D8[("D8: erp_report_snapshot")]

    SP -->|"Bộ lọc báo cáo cá nhân"| P5
    MG -->|"Bộ lọc đội / toàn bộ"| P5
    D1 -->|"Bản ghi Lead/Cơ hội, stage, lost_reason"| P5
    D4 -->|"Số liệu cảnh báo trùng"| P5
    D5 -->|"Điểm/hạng AI (ai_priority)"| P5
    D6 -->|"Dữ liệu hoạt động chăm sóc"| P5
    P5 -->|"Lưu bản chụp JSON"| D8
    P5 -->|"Kết quả báo cáo"| SP
    P5 -->|"Kết quả báo cáo"| MG
```

## 5. Class Diagram (UML)

```mermaid
classDiagram
    class ReportFilter {
        <<dataclass>>
        +Optional~date~ date_from
        +Optional~date~ date_to
        +Optional~int~ user_id
        +str role
        +Optional~int~ team_id
        +Optional~int~ requested_user_id
        +bool scope_all_team
        +validate() None
    }
    class BaseReportGenerator {
        <<abstract>>
        +ReportFilter report_filter
        +__init__(report_filter) None
        #_validate_access() None
        #_filter_records(records, include_open) list
        +generate(records)* dict
    }
    class PipelineFunnelReport {
        +tuple STAGES
        +generate(records) dict
    }
    class LostReasonReport {
        +generate(records) dict
    }
    class AICalibrationReport {
        +str high_priority_threshold
        +__init__(report_filter, high_priority_threshold) None
        +generate(records) dict
    }
    BaseReportGenerator <|-- PipelineFunnelReport
    BaseReportGenerator <|-- LostReasonReport
    BaseReportGenerator <|-- AICalibrationReport
    BaseReportGenerator --> ReportFilter : sử dụng
```

## 6. ERD phần `ERP_REPORT_SNAPSHOT` (D8)

```mermaid
erDiagram
    RES_USERS ||--o{ ERP_REPORT_SNAPSHOT : created_by
    CRM_TEAM |o--o{ ERP_REPORT_SNAPSHOT : team_id
    ERP_REPORT_SNAPSHOT {
        int id PK
        string report_type
        date date_from
        date date_to
        int team_id FK
        int created_by FK
        text payload_json
    }
```

## 7. Bảng ánh xạ Unit Test (`tests_unit/test_flow5_reporting.py`)

| Nhóm kiểm thử | Tên hàm test | Kỳ vọng |
|---|---|---|
| Tập rỗng | `test_empty_pipeline` | `total=0`, `win_rate=0.0`, `total_won_revenue=0.0` |
| Tập rỗng | `test_empty_lost_and_ai` | `total_lost=0`, `reasons={}`, `total=0`, `accuracy=0.0` |
| Quyền Salesperson | `test_salesperson_no_all_team` | Ném `PermissionError` |
| Quyền Salesperson | `test_salesperson_cannot_query_other_user` | Ném `PermissionError` |
| Quyền Salesperson | `test_salesperson_none_user_id_blocked` | Ném `PermissionError` |
| Quyền Manager | `test_manager_default_self_only_when_no_team_and_not_all_team` | Chỉ lấy bản ghi của chính `user_id=1` (`total=2`) |
| Quyền Manager | `test_manager_scope_all_team_true` | Lấy đủ 5 bản ghi (`won_count=2`) |
| Quyền Manager | `test_manager_team_id_filters_team_even_if_scope_all_team_true` | Lọc theo `team_id=20` (`total=2`) |
| Quyền Manager | `test_manager_both_team_id_and_requested_user_id` | Kết hợp AND cả hai điều kiện (`0` và `2`) |
| Phễu cơ hội | `test_pipeline_total_ignores_unknown_stage` | Bỏ qua `"unknown_stage"` (`total=1`) |
| Lý do mất | `test_lost_reason_handles_normal_blank_and_none` | `"   "` và `None` gộp vào `"Unspecified"` (`2`) |
| Hiệu chuẩn AI | `test_ai_calibration_medium_threshold_and_legacy_int` | Nhận cả Enum lẫn int `2`/`3` (`tp=2, tn=1, fp=1, fn=0`) |
| Hiệu chuẩn AI | `test_ai_calibration_skips_missing_or_invalid_priority` | Bỏ qua `None` và `"urgent"` (`total=1, tp=1`) |
| Hiệu chuẩn AI | `test_ai_calibration_invalid_threshold` | Ném `ValueError` |
| Biên validation | `test_date_from_after_date_to` | Ném `ValueError` |
| Biên validation | `test_invalid_date_string_with_trailing_chars` | `"2026-01-10abc"` ném `ValueError` |
| Biên validation | `test_invalid_role` | `"admin"` ném `ValueError` |
| Biên validation | `test_invalid_team_id_and_requested_user_id_values` | `True`, `False`, `0`, `-1` ném `ValueError` |

## 8. Phạm vi tích hợp Tuần 3

- Bổ sung tầng `models/` kết nối Odoo ORM để đọc dữ liệu thật từ `D1`, `D4`, `D5`, `D6` và ghi bản chụp vào `D8` (`erp_report_snapshot`).
- Thống nhất với nhóm nếu muốn đổi công thức `win_rate` từ `won / total` sang `won / (won + lost)`.
- Hợp đồng `_parse_date` hiện hỗ trợ `date`, `datetime` và chuỗi `YYYY-MM-DD`; nếu cần nhận chuỗi ISO datetime đầy đủ thì cập nhật ở tầng tích hợp.
