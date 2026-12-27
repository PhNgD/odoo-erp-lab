# Tổng quan Kiến trúc & Thiết kế Hệ thống — ERP CRM Student

- **Nền tảng:** Odoo 19.0 Community + PostgreSQL 15 (Docker Compose, database sạch không Demo data)
- **Kho mã nguồn (Public):** `PhNgD/odoo-erp-lab` | **Jira:** `odoo-erp-lab-CRM`
- **Module tùy chỉnh:** `erp_crm_student` (không sửa mã nguồn gốc Odoo)

## 1. Phân chia 5 Main Flow (1 thành viên = 1 Flow trọn gói)

| Flow | DFD | Thẻ Jira | Thành viên | Phạm vi chính |
| :--- | :--- | :--- | :--- | :--- |
| Flow 1 | `P1` | `KAN-13` | `Yến` | Vòng đời Lead/Cơ hội & Đóng Thắng/Mất |
| Flow 2 | `P2` | `KAN-14` | `Nhu Ngoc` | Kiểm soát Consent (`QT5`) & Phát hiện trùng lặp (`CRM-AI-02`) |
| Flow 3 | `P3` | `KAN-12` | `phngduy` | Chấm điểm tiềm năng Lead (`CRM-AI-01`) & Kiến trúc tổng |
| Flow 4 | `P4` | `KAN-15` | `Tien Thuy Dinh` | Phân công phụ trách & Lịch hoạt động chăm sóc (`mail.activity`) |
| Flow 5 | `P5` | *(tạo bù Flow 5)* | Thành viên thứ 5 | Báo cáo KPI chuyển đổi, đối chiếu AI & phân quyền xem |

## 2. Yêu cầu phi chức năng (NFR)

- **Usability:** Giao diện Odoo CRM quen thuộc, thông báo lỗi rõ ràng, nhất quán.
- **Reliability:** Dùng transaction mặc định của Odoo ORM (không tự `commit()` rời rạc), ràng buộc `UNIQUE`/`CHECK`, kiểm tra input tại tầng `services/`.
- **Performance:** Các hàm xử lý thuần Python ở `services/` phản hồi nhanh với danh sách lead mức lab.
- **Security:** Không đưa `.env`, mật khẩu thật, PII khách hàng thật hay file CSV dataset (`sales_pipeline.csv`, `bank-additional-full.csv`) lên GitHub Public; bật email `noreply`; phân quyền `salesperson` vs `manager`.
- **Design Constraints:** Tách 2 tầng: Tầng 1 `services/` thuần Python OOP (`ABC`, `@dataclass`, `Enum` chung tại `services/constants.py`) + Tầng 2 `models/` Odoo ORM.

## 3. Use Case Tổng quan

```mermaid
flowchart LR
    SP["Actor: Nhân viên kinh doanh<br/>(Salesperson)"]
    MG["Actor: Quản lý CRM<br/>(Manager)"]
    AI["Actor: Hệ thống AI nội bộ"]

    subgraph SYS["ERP CRM STUDENT (Odoo 19.0)"]
        UC1(["Quản lý Pipeline &<br/>Đóng Thắng/Mất (Flow 1)"])
        UC2(["Kiểm soát Consent QT5 &<br/>Phát hiện trùng lặp (Flow 2)"])
        UC3(["Chấm điểm tiềm năng Lead<br/>CRM-AI-01 (Flow 3)"])
        UC4(["Phân công & Lịch chăm sóc<br/>mail.activity (Flow 4)"])
        UC5(["Báo cáo KPI &<br/>Đối chiếu AI (Flow 5)"])
    end

    SP --- UC1
    SP --- UC2
    SP --- UC3
    SP --- UC4
    SP --- UC5
    MG --- UC4
    MG --- UC5
    AI --- UC2
    AI --- UC3
```

## 4. DFD Level 0 & Level 1

Quy ước bắt buộc: **Đọc: Kho -> Tiến trình**, **Ghi: Tiến trình -> Kho**. Không nối thẳng Tác nhân <-> Kho hoặc Kho <-> Kho.

```mermaid
flowchart LR
    E1["Nhân viên kinh doanh"]
    E2["Quản lý CRM"]
    E3["Tập dữ liệu test local<br/>(không đẩy GitHub)"]
    P0(("0. ERP CRM<br/>STUDENT"))

    E1 -->|"Lead, thao tác Pipeline, chăm sóc"| P0
    P0 -->|"Điểm AI, cảnh báo trùng, nhắc việc"| E1
    E2 -->|"Bộ lọc báo cáo theo quyền"| P0
    P0 -->|"Báo cáo KPI & đối chiếu AI"| E2
    E3 -.->|"Dữ liệu khảo sát local"| P0
```

```mermaid
flowchart LR
    E1["Nhân viên kinh doanh"]
    E2["Quản lý CRM"]
    E3["Tập dữ liệu test local"]

    P1(("P1: Pipeline &<br/>Thắng/Mất"))
    P2(("P2: Consent QT5 &<br/>Trùng lặp"))
    P3(("P3: Chấm điểm AI<br/>CRM-AI-01"))
    P4(("P4: Phân công &<br/>Activity"))
    P5(("P5: Báo cáo KPI &<br/>Đối chiếu AI"))

    D1[("D1: crm_lead")]
    D2[("D2: res_partner & erp_consent_log")]
    D3[("D3: crm_stage & crm_lost_reason")]
    D4[("D4: erp_duplicate_alert")]
    D5[("D5: erp_lead_score_log")]
    D6[("D6: mail_activity")]
    D7[("D7: erp_assignment_log")]
    D8[("D8: erp_report_snapshot")]

    E1 -->|"Tạo/sửa lead, Thắng/Mất"| P1
    D3 -->|"Quy tắc stage & lý do mất"| P1
    D1 -->|"Trạng thái hiện tại"| P1
    P1 -->|"Cập nhật stage/kết quả"| D1
    P1 -->|"Thông tin liên hệ"| P2

    E3 -.->|"Tập test local"| P2
    D2 -->|"Trạng thái consent"| P2
    P2 -->|"Ghi bằng chứng QT5"| D2
    D1 -->|"Ứng viên đối chiếu"| P2
    P2 -->|"Cảnh báo cặp trùng"| D4
    P2 -->|"Cập nhật khóa chuẩn hóa & consent"| D1

    D1 -->|"Đặc trưng lead"| P3
    P3 -->|"Ghi lịch sử điểm & lý do"| D5
    P3 -->|"Cập nhật ai_score, ai_priority"| D1

    D1 -->|"Lead cần chăm sóc & hạng"| P4
    D6 -->|"Lịch hẹn & hạn cũ"| P4
    P4 -->|"Tạo/cập nhật nhắc việc"| D6
    P4 -->|"Ghi lịch sử phân công"| D7
    P4 -->|"Nhắc việc quá hạn"| E1

    D1 -->|"Dữ liệu Pipeline"| P5
    D4 -->|"Thống kê trùng lặp"| P5
    D5 -->|"Điểm AI lịch sử"| P5
    D6 -->|"Số việc quá hạn"| P5
    P5 -->|"Lưu bản chụp báo cáo"| D8
    P5 -->|"Dashboard/KPI theo quyền"| E2
```

## 5. ERD Tổng (PostgreSQL 15 — Bảng gốc Odoo + Bảng mở rộng `erp_*`)

```mermaid
erDiagram
    RES_USERS {
        int id PK
        string login
    }
    CRM_TEAM {
        int id PK
        string name
    }
    RES_PARTNER {
        int id PK
        string name
        string email
        string phone
    }
    CRM_STAGE {
        int id PK
        string name
        int sequence
        bool is_won
    }
    CRM_LOST_REASON {
        int id PK
        string name
    }
    CRM_LEAD {
        int id PK
        string name
        int user_id FK
        int team_id FK
        int partner_id FK
        int stage_id FK
        int lost_reason_id FK
        float expected_revenue
        float ai_score
        string ai_priority
        bool consent_granted
        string phone_norm
        string email_norm
    }
    MAIL_ACTIVITY {
        int id PK
        string res_model
        int res_id
        int user_id FK
        date date_deadline
        string summary
    }
    ERP_CONSENT_LOG {
        int id PK
        int lead_id FK
        int partner_id FK
        bool granted
        string channel
        datetime recorded_at
    }
    ERP_DUPLICATE_ALERT {
        int id PK
        int source_lead_id FK
        int matched_lead_id FK
        float similarity_score
        string match_rule
        string status
    }
    ERP_LEAD_SCORE_LOG {
        int id PK
        int lead_id FK
        float score
        string priority_tier
        string scorer_version
        bool eligible_for_outreach
        text reasons_json
        datetime created_at
    }
    ERP_ASSIGNMENT_LOG {
        int id PK
        int lead_id FK
        int assigned_user_id FK
        string strategy_name
        datetime assigned_at
    }
    ERP_REPORT_SNAPSHOT {
        int id PK
        int team_id FK
        int created_by FK
        string report_type
        date date_from
        date date_to
        text payload_json
    }

    RES_USERS ||--o{ CRM_LEAD : "phu trach"
    CRM_TEAM ||--o{ CRM_LEAD : "thuoc doi"
    RES_PARTNER |o--o{ CRM_LEAD : "khach hang"
    CRM_STAGE ||--o{ CRM_LEAD : "o giai doan"
    CRM_LOST_REASON |o--o{ CRM_LEAD : "ly do mat"
    CRM_LEAD ||--o{ MAIL_ACTIVITY : "lich cham soc"
    RES_USERS ||--o{ MAIL_ACTIVITY : "duoc giao viec"
    CRM_LEAD ||--o{ ERP_CONSENT_LOG : "bang chung QT5"
    RES_PARTNER |o--o{ ERP_CONSENT_LOG : "gan doi tac"
    CRM_LEAD ||--o{ ERP_DUPLICATE_ALERT : "ban ghi goc"
    CRM_LEAD ||--o{ ERP_DUPLICATE_ALERT : "ban ghi trung"
    CRM_LEAD ||--o{ ERP_LEAD_SCORE_LOG : "lich su diem"
    CRM_LEAD ||--o{ ERP_ASSIGNMENT_LOG : "lich su phan cong"
    RES_USERS ||--o{ ERP_ASSIGNMENT_LOG : "nhan vien nhan"
    CRM_TEAM |o--o{ ERP_REPORT_SNAPSHOT : "pham vi doi"
    RES_USERS ||--o{ ERP_REPORT_SNAPSHOT : "nguoi xuat"
```
