# Flow 3 (`P3`) — Chấm điểm tiềm năng Lead (`CRM-AI-01`)

- **Phụ trách:** `phngduy` (`KAN-12`)
- **File code:** `services/constants.py`, `services/flow3_scoring.py`
- **File test:** `tests_unit/test_flow3_scoring.py`

## 1. Requirement chi tiết

- **Mục tiêu:** Chấm điểm tiềm năng Lead trên thang `0–100`, gán hạng ưu tiên (`low` / `medium` / `high`) kèm lý do minh bạch để lưu vào lịch sử và hỗ trợ phân công (Flow 4).
- **Tác nhân:** Nhân viên kinh doanh (kích hoạt chấm điểm), Hệ thống AI nội bộ (`RuleBasedScorer` mặc định, sẵn sàng cắm `MLScorer`).
- **Pre-conditions:** Lead đã tồn tại với `lead_id` nguyên dương và các trường đặc trưng cơ bản.
- **Post-conditions:** Trả về `ScoringResult`; khi nối Odoo ORM sẽ ghi log vào `erp_lead_score_log` và cập nhật `ai_score`, `ai_priority` trên `crm_lead`.
- **Hợp đồng vào – ra (Input / Output Contract):**
  - Input (`LeadFeatures`): `lead_id: int (> 0)`, `expected_revenue: float (hữu hạn, >= 0)`, `has_email: bool`, `has_phone: bool`, `consent_granted: bool`.
  - Output (`ScoringResult`): `lead_id`, `score (0.0–100.0)`, `priority_tier (PriorityTier)`, `scorer_version`, `eligible_for_outreach (bool)`, `reasons (tuple[str, ...])`.
- **Quy tắc trọng số mặc định (`RuleBasedScorer`):** `revenue = 30`, `email = 25`, `phone = 25`, `consent = 20`. Ngưỡng hạng: `>= 70` → `high`, `>= 40` → `medium`, `< 40` → `low`.
- **Luồng chính:** Nhận `LeadFeatures` → kiểm tra hợp lệ → cộng trọng số hoặc gọi mô hình ML → kẹp điểm `[0, 100]` → ánh xạ hạng → trả `ScoringResult`.
- **Luồng thay thế (QT5):** Nếu `consent_granted = False`, vẫn chấm điểm nội bộ để phân loại nhưng **không cộng điểm consent**, gắn `eligible_for_outreach = False` và ghi rõ lý do `QT5`.
- **Luồng ngoại lệ:** `expected_revenue` âm / `NaN` / `inf`, sai kiểu dữ liệu, `lead_id <= 0`, trọng số thiếu/thừa/âm/tổng bằng 0, `MLScorer` chưa nạp model hoặc trả xác suất ngoài `[0, 1]` → ném `ScoringError`.
- **Tiêu chí nghiệm thu (Given – When – Then):**
  - *Given* lead có doanh thu `50000`, email, SĐT và consent `True` → *When* gọi `RuleBasedScorer.score()` → *Then* `score = 100.0`, `priority_tier = HIGH`, `eligible_for_outreach = True`, `4` lý do.
  - *Given* lead có email, SĐT, consent `True`, doanh thu `0` → *When* chấm → *Then* `score = 70.0`, `priority_tier = HIGH`.
  - *Given* lead có `expected_revenue = -1` → *When* chấm → *Then* ném `ScoringError`.

## 2. Đặc tả Use Case (chuẩn 7 dòng)

- **Description:** Chấm điểm tiềm năng và phân hạng ưu tiên cho Lead CRM (`CRM-AI-01`) kèm giải thích lý do và kiểm tra điều kiện đồng ý liên hệ `QT5`.
- **Main Flow:**
  1. Người dùng/hệ thống gửi vector đặc trưng `LeadFeatures` từ bản ghi `crm.lead`.
  2. Tầng Service kiểm tra kiểu dữ liệu và miền giá trị hợp lệ.
  3. Chiến lược chấm điểm (`RuleBasedScorer` hoặc `MLScorer`) tính điểm thô và sinh danh sách lý do.
  4. Hệ thống kẹp điểm vào `[0, 100]` và ánh xạ sang `PriorityTier` (`low`/`medium`/`high`).
  5. Hệ thống trả `ScoringResult` (và cung cấp `to_log_dict()` để ghi `erp_lead_score_log`).
- **Alternative/Exception Flow:** Thiếu `consent_granted` (`QT5`) → giữ `eligible_for_outreach = False` và thêm ghi chú `QT5`. Dữ liệu đầu vào lỗi hoặc mô hình ML chưa nạp/lỗi → ném `ScoringError`, không làm thay đổi trạng thái Lead.
- **Special Requirements:** Thuật toán minh bạch, cho phép đổi chiến lược (`RuleBasedScorer` ↔ `MLScorer`) mà không sửa nơi gọi.
- **Pre-conditions:** Đã có `lead_id` hợp lệ và cấu hình trọng số (hoặc model ML đã huấn luyện cục bộ).
- **Post-conditions:** Tạo đối tượng `ScoringResult` bất biến (`frozen=True`) sẵn sàng lưu lịch sử.
- **Extension Points:** Được gọi tiếp từ bước xác thực dữ liệu của Flow 2; kết quả hạng ưu tiên cung cấp đầu vào cho phân công tại Flow 4.

## 3. Activity / Flowchart (`P3`)

```mermaid
flowchart TD
    S(["Bắt đầu: Yêu cầu chấm điểm Lead"]) --> IN[/"Nhận LeadFeatures<br/>(lead_id, revenue, email, phone, consent)"/]
    IN --> D1{"Dữ liệu đầu vào hợp lệ?"}
    D1 -- "Không" --> ERR["Ném ScoringError"]
    ERR --> E1(["Kết thúc lỗi"])
    D1 -- "Có" --> D2{"Chiến lược chấm điểm?"}
    D2 -- "RuleBasedScorer" --> P1["Cộng trọng số revenue, email, phone"]
    D2 -- "MLScorer" --> D3{"Đã nạp model ML &<br/>xác suất thuộc [0, 1]?"}
    D3 -- "Không" --> ERR
    D3 -- "Có" --> P2["Quy đổi xác suất * 100"]
    P1 --> D4{"consent_granted = True?<br/>(QT5)"}
    D4 -- "Có" --> P3["Cộng trọng số consent &<br/>eligible_for_outreach = True"]
    D4 -- "Không" --> P4["Ghi lý do thiếu QT5 &<br/>eligible_for_outreach = False"]
    P2 --> P5["Kẹp điểm [0, 100] & ánh xạ PriorityTier"]
    P3 --> P5
    P4 --> P5
    P5 --> OUT[/"Trả ScoringResult & to_log_dict()"/]
    OUT -.-> DB[("D5: erp_lead_score_log<br/>(khi nối Odoo ORM)")]
    OUT --> E2(["Kết thúc thành công"])
```

## 4. DFD riêng tiến trình `P3`

| Mã | Dữ liệu VÀO | Phép biến đổi | Dữ liệu RA | Kho tác động |
| :--- | :--- | :--- | :--- | :--- |
| **`P3`** | Vector `LeadFeatures` từ `crm_lead` | Kiểm tra hợp lệ, tính điểm theo trọng số hoặc xác suất ML, kẹp `[0, 100]`, gán hạng `PriorityTier` + gắn cờ `QT5` | `ScoringResult` + `reasons_json` | Đọc `D1`, ghi `D5` (`erp_lead_score_log`), cập nhật `ai_score`/`ai_priority` vào `D1` |

```mermaid
flowchart LR
    D1[("D1: crm_lead")]
    P3(("P3: Chấm điểm AI<br/>(Flow 3)"))
    D5[("D5: erp_lead_score_log")]

    D1 -->|"Đặc trưng lead (revenue, contact, consent)"| P3
    P3 -->|"Cập nhật ai_score, ai_priority"| D1
    P3 -->|"Lưu lịch sử điểm, phiên bản, reasons_json"| D5
```

## 5. Class Diagram (UML) & ERD phần mình

```mermaid
classDiagram
    class PriorityTier {
        <<Enum>>
        LOW = "low"
        MEDIUM = "medium"
        HIGH = "high"
    }
    class LeadFeatures {
        <<dataclass>>
        +int lead_id
        +float expected_revenue
        +bool has_email
        +bool has_phone
        +bool consent_granted
    }
    class ScoringResult {
        <<dataclass>>
        +int lead_id
        +float score
        +PriorityTier priority_tier
        +str scorer_version
        +bool eligible_for_outreach
        +tuple reasons
        +to_log_dict() dict
    }
    class BaseLeadScorer {
        <<abstract>>
        +str VERSION
        +score(features)* ScoringResult
        +score_batch(items) list
        #_validate_features(features) None
        #_clamp_score(value) float
        #_to_tier(value) PriorityTier
    }
    class RuleBasedScorer {
        +str VERSION
        +dict DEFAULT_WEIGHTS
        -dict _weights
        +weights dict
        +score(features) ScoringResult
    }
    class MLScorer {
        -Any _model
        +str VERSION
        +score(features) ScoringResult
    }

    BaseLeadScorer <|-- RuleBasedScorer
    BaseLeadScorer <|-- MLScorer
    BaseLeadScorer ..> LeadFeatures : nhan
    BaseLeadScorer ..> ScoringResult : tra ve
    ScoringResult --> PriorityTier : su dung
```

*Cột bảng mở rộng liên quan:* `erp_lead_score_log(id PK, lead_id FK -> crm_lead.id, score, priority_tier, scorer_version, eligible_for_outreach, reasons_json, created_at)` — khớp 100% các khóa trả về của `ScoringResult.to_log_dict()`.

## 6. Bảng ánh xạ Unit Test (`tests_unit/test_flow3_scoring.py`)

| Nhóm kiểm thử | Tên hàm test | Kỳ vọng |
| :--- | :--- | :--- |
| Happy path | `test_full_qualified_lead_scores_100_high` | `100.0`, `HIGH`, `eligible=True`, 4 lý do |
| Thiếu consent (`QT5`) | `test_empty_lead_scores_0_low_and_blocks_outreach` | `0.0`, `LOW`, `eligible=False`, chứa `QT5` |
| Biên mặc định | `test_default_weights_exact_high_boundary_70` | `70.0`, `HIGH` |
| Biên tùy chỉnh | `test_tier_boundaries_39_40_69_70` | `39→LOW`, `40→MEDIUM`, `69→MEDIUM`, `70→HIGH` |
| Kẹp biên trên | `test_clamping_upper_bound_100` | Tổng `150` → kẹp về `100.0` |
| Âm tính đầu vào | `test_negative_revenue_and_non_finite_raise_error` | `-1`, `nan`, `inf`, `bool` → `ScoringError` |
| Âm tính kiểu dữ liệu | `test_invalid_lead_id_and_non_bool_raise_error` | `lead_id<=0`, `bool`, chuỗi → `ScoringError` |
| Âm tính cấu hình | `test_invalid_weights_configuration_raises_error` | Thiếu/thừa/âm/toàn 0 → `ScoringError` |
| Đóng gói (OOP) | `test_weights_encapsulation_returns_copy` | Sửa dict ngoài không đổi `_weights` |
| Đa hình (OOP) | `test_ml_scorer_polymorphism_and_guards` | `model=None`/xác suất `1.2` lỗi; `0.75` → `75.0 HIGH` |
| Hàng loạt | `test_score_batch_handles_empty_and_multiple` | `[] → []`, danh sách 2 lead trả `[0.0, 100.0]` |
| Tương thích DB | `test_to_log_dict_serializes_for_db` | `reasons_json` parse được, `priority_tier="high"` |