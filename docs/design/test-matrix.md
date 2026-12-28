# Ma trận kiểm thử – CRM Flow 4 và kiểm thử chéo

## 1. Mục đích

File này tổng hợp các trường hợp kiểm thử của nhóm, tập trung vào chức năng phân công Lead, tạo Activity và kiểm tra hoạt động quá hạn.

Ngoài kiểm thử riêng Flow 4, nhóm sử dụng ma trận để liên kết các ca kiểm thử từ KAN-11 với năm Flow nghiệp vụ, đồng thời tổ chức kiểm thử chéo giữa các thành viên.

## 2. Quy ước kết quả

- Pass: Kết quả thực tế khớp với kết quả mong đợi và có bằng chứng.
- Fail: Kết quả thực tế không khớp với kết quả mong đợi.
- Blocked: Chưa thể kiểm thử do thiếu môi trường, dữ liệu hoặc chức năng phụ thuộc.
- Not Run: Chưa thực hiện kiểm thử.

Không đánh dấu Pass khi chưa chạy thực tế.

## 3. Danh sách ca kiểm thử Flow 4

| Mã ca | Flow | Tiền điều kiện | Input | Kết quả kỳ vọng | Thực tế | Pass/Fail | Bằng chứng | Tầng test |
|---|---|---|---|---|---|---|---|---|
| P4-01 | Flow 4 | Có nhiều nhân viên hợp lệ | Nhiều Lead và danh sách nhân viên | Phân công xoay vòng đúng thứ tự | Chưa chạy | Not Run | Chưa có | Unit |
| P4-02 | Flow 4 | Danh sách nhân viên rỗng | employees = [] | Không phân công, thông báo lỗi phù hợp | Chưa chạy | Not Run | Chưa có | Unit |
| P4-03 | Flow 4 | Có nhân viên hợp lệ | Lead có mức ưu tiên High | Áp dụng chiến lược ưu tiên theo quy tắc đã chốt | Chưa chạy | Not Run | Chưa có | Unit |
| P4-04 | Flow 4 | Có Activity chưa hoàn thành | Deadline bằng ngày hiện tại | Không bị tính là quá hạn | Chưa chạy | Not Run | Chưa có | Unit |
| P4-05 | Flow 4 | Có Activity chưa hoàn thành | Deadline trước ngày hiện tại 1 ngày | Được nhận diện là quá hạn | Chưa chạy | Not Run | Chưa có | Unit |
| P4-06 | Flow 4 | Activity đã hoàn thành | Deadline trước ngày hiện tại | Không cảnh báo quá hạn | Chưa chạy | Not Run | Chưa có | Unit |
| P4-07 | Flow 4 | Có Lead và nhân viên hợp lệ | Gửi lại cùng yêu cầu phân công | Không tạo Activity trùng ngoài ý muốn | Chưa chạy | Not Run | Chưa có | Integration |
| P4-08 | Flow 4 | Người dùng không có quyền | Yêu cầu phân công Lead | Hệ thống từ chối thao tác | Chưa chạy | Not Run | Chưa có | Integration, UAT |

## 4. Ma trận ánh xạ test case KAN-11 sang 5 Flow

| Mã KAN-11 | Flow | Nội dung / ghi chú |
|---|---|---|
| CRM-01 đến CRM-04 | Flow 1 | Tạo Lead, thiếu dữ liệu, gửi lại yêu cầu, email dùng chung |
| CRM-05 | Flow 4 | Phân công sai quyền |
| CRM-06 đến CRM-11 | Flow 1 | Chuyển đổi Lead, pipeline, đóng cơ hội |
| CRM-12 đến CRM-15 | Flow 4 | Tạo hoạt động, quá hạn, lịch lặp, ghi chú riêng |
| CRM-16, CRM-17 | Chờ chốt | Bàn giao báo giá, chờ chốt app Sales |
| CRM-18, CRM-19 | Flow 2 | Hợp nhất hồ sơ, trùng tên khác người |
| CRM-20 đến CRM-24 | Flow 3 | CRM-AI-01: chấm điểm Lead |
| CRM-25 đến CRM-30 | Flow 2 | CRM-AI-02: phát hiện trùng |
| CRM-31, CRM-32 | Flow 2 / 4 / 5 | Quyền qua URL trực tiếp, thu hồi quyền |
| CRM-33 | Flow 1 & Flow 2 | QT1: chuẩn hóa email/SĐT, nhu cầu ≥ 1 dòng |
| CRM-34 | Flow 1 | QT2: chặn nhảy cóc giai đoạn Pipeline |
| CRM-35 | Flow 1 | QT2: cấm xóa cứng (`unlink`), chỉ Lưu trữ (`active = False`) |
| CRM-36 | Flow 4 | QT3: SLA phản hồi 24h / leo thang 3–7–14 ngày **[Chờ hỏi GV]** |
| CRM-37 | Flow 2 | QT5: chặn chuyển đổi/liên hệ khi chưa đồng ý |
| CRM-38 | Flow 2 & Flow 3 | QT5: rút lại đồng ý, loại khỏi tập huấn luyện `CRM-AI-01` |
| CRM-39 | Flow 2 | QT4: User chỉ gắn cờ nghi trùng, Manager duyệt gộp & Archive bản phụ |
Bản KAN-11 đang dùng kết thúc ở CRM-32. CRM-33 đến CRM-39 (gồm CRM-36 SLA) chờ bản cập nhật.

## 5. Phân công kiểm thử chéo

Kiểm thử theo vòng tròn 1→2→3→4→5→1.

| Người thực hiện | Flow phụ trách | Kiểm thử phần của |
|---|---|---|
| Yến | Flow 1 (KAN-13) | Nhu Ngoc – Flow 2 |
| Nhu Ngoc | Flow 2 (KAN-14) | phngduy – Flow 3 |
| phngduy | Flow 3 (KAN-12) | Tien Thuy Dinh – Flow 4 |
| Tien Thuy Dinh | Flow 4 (KAN-15) | Hồng Ân Nguyễn – Flow 5 |
| Hồng Ân Nguyễn | Flow 5 (KAN-16) | Yến – Flow 1 |

## 6. Ghi nhận kết quả

Sau khi chạy mỗi test case, người kiểm thử cần cập nhật:
- Kết quả thực tế.
- Trạng thái Pass/Fail/Blocked.
- Ảnh chụp hoặc log chứng minh.
- Lỗi phát hiện và người phụ trách sửa lỗi.

## 7. Kết luận

Ma trận này được sử dụng để theo dõi tiến độ kiểm thử, tránh bỏ sót các trường hợp biên và giúp các thành viên kiểm tra chéo chức năng của nhau.

Các ca kiểm thử chỉ được xác nhận hoàn thành sau khi đã thực hiện trên môi trường phù hợp và có bằng chứng.
