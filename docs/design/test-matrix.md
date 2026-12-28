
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

| Mã ca | Flow | Tiền điều kiện | Input | Kết quả kỳ vọng | Thực tế | Pass/Fail | Bằng chứng |
|---|---|---|---|---|---|---|---|
| P4-01 | Flow 4 | Có nhiều nhân viên hợp lệ | Nhiều Lead và danh sách nhân viên | Phân công xoay vòng đúng thứ tự | Chưa chạy | Not Run | Chưa có |
| P4-02 | Flow 4 | Danh sách nhân viên rỗng | employees = [] | Không phân công, thông báo lỗi phù hợp | Chưa chạy | Not Run | Chưa có |
| P4-03 | Flow 4 | Có nhân viên hợp lệ | Lead có mức ưu tiên High | Áp dụng chiến lược ưu tiên theo quy tắc đã chốt | Chưa chạy | Not Run | Chưa có |
| P4-04 | Flow 4 | Có Activity chưa hoàn thành | Deadline bằng ngày hiện tại | Không bị tính là quá hạn | Chưa chạy | Not Run | Chưa có |
| P4-05 | Flow 4 | Có Activity chưa hoàn thành | Deadline trước ngày hiện tại 1 ngày | Được nhận diện là quá hạn | Chưa chạy | Not Run | Chưa có |
| P4-06 | Flow 4 | Activity đã hoàn thành | Deadline trước ngày hiện tại | Không cảnh báo quá hạn | Chưa chạy | Not Run | Chưa có |
| P4-07 | Flow 4 | Có Lead và nhân viên hợp lệ | Gửi lại cùng yêu cầu phân công | Không tạo Activity trùng ngoài ý muốn | Chưa chạy | Not Run | Chưa có |
| P4-08 | Flow 4 | Người dùng không có quyền | Yêu cầu phân công Lead | Hệ thống từ chối thao tác | Chưa chạy | Not Run | Chưa có |

## 4. Ma trận ánh xạ test case KAN-11 sang 5 Flow

| Mã KAN-11 | Flow liên quan | Nội dung |
|---|---|---|
| CRM-01 đến CRM-05 | Flow 1 | Tiếp nhận và phân công Lead |
| CRM-06 đến CRM-08 | Flow 2 | Đánh giá Lead và tạo cơ hội |
| CRM-09 đến CRM-11 | Flow 3 | Quản lý pipeline |
| CRM-12 đến CRM-15 | Flow 4 | Hoạt động chăm sóc |
| CRM-16 đến CRM-19 | Flow 5 | Bàn giao báo giá và hồ sơ trùng |
| CRM-20 đến CRM-24 | AI Flow 1 | Chấm xác suất chuyển đổi |
| CRM-25 đến CRM-30 | AI Flow 2 | Phát hiện hồ sơ trùng |
| CRM-31 đến CRM-32 | Kiểm thử quyền | Kiểm tra URL trực tiếp và thu hồi quyền |

## 5. Phân công kiểm thử chéo

Nhóm có 5 thành viên, áp dụng kiểm thử chéo theo vòng tròn:

| Người thực hiện | Kiểm thử phần của |
|---|---|
| Thành viên 1 | Thành viên 2 |
| Thành viên 2 | Thành viên 3 |
| Thành viên 3 | Thành viên 4 |
| Thành viên 4 | Thành viên 5 |
| Thành viên 5 | Thành viên 1 |

Tên thành viên và mã Flow cần được thay bằng phân công thực tế của nhóm.

## 6. Ghi nhận kết quả

Sau khi chạy mỗi test case, người kiểm thử cần cập nhật:
- Kết quả thực tế.
- Trạng thái Pass/Fail/Blocked.
- Ảnh chụp hoặc log chứng minh.
- Lỗi phát hiện và người phụ trách sửa lỗi.

## 7. Kết luận

Ma trận này được sử dụng để theo dõi tiến độ kiểm thử, tránh bỏ sót các trường hợp biên và giúp các thành viên kiểm tra chéo chức năng của nhau.

Các ca kiểm thử chỉ được xác nhận hoàn thành sau khi đã thực hiện trên môi trường phù hợp và có bằng chứng.

