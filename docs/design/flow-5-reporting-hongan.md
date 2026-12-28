# Thiết kế Flow 5 – Reporting & Analytics (`KAN-16`)

## 1. Mục tiêu & Phạm vi
Flow 5 cung cấp lớp sinh báo cáo OOP phục vụ phân tích hiệu suất kinh doanh và hiệu chuẩn AI:
- `PipelineFunnelReport`: Thống kê số lượng cơ hội theo từng `LeadStageCode`, tỷ lệ chốt (`win_rate`) và doanh thu thắng.
- `LostReasonReport`: Phân tích tỷ trọng lý do mất cơ hội.
- `AICalibrationReport`: Đánh giá ma trận nhầm lẫn (TP/FP/TN/FN), `accuracy`, `precision`, `recall` của nhãn ưu tiên AI (`"low" / "medium" / "high"` hoặc giá trị số nguyên cũ `1 / 2 / 3`; bỏ qua bản ghi thiếu/sai `ai_priority`).

## 2. Đặc tả Use Case

### Sơ đồ Use Case
```mermaid
flowchart LR
    SP[Salesperson] --> UC1((Xem báo cáo cá nhân))
    MG[Sales Manager] --> UC2((Xem báo cáo team / toàn bộ))
    UC1 --> UC3((Sinh Pipeline Funnel))
    UC1 --> UC4((Sinh Lost Reason))
    UC1 --> UC5((Sinh AI Calibration))
    UC2 --> UC3
    UC2 --> UC4
    UC2 --> UC5