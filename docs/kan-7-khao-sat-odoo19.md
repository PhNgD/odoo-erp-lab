# KHẢO SÁT ODOO 19.0 – CRM

## 1. Mục tiêu
Cài đặt và khảo sát ứng dụng CRM trên Odoo 19.0 theo cấu hình Docker do nhóm cung cấp. Ghi nhận các trường thông tin và chức năng có sẵn trong CRM.

## 2. Môi trường cài đặt
- Phiên bản: Odoo 19.0.
- Phương thức cài đặt: Docker Compose.
- Địa chỉ truy cập: http://localhost:8069
- Ứng dụng khảo sát: CRM.
- Dữ liệu thử nghiệm: Các cơ hội khách hàng giả lập, không sử dụng dữ liệu khách hàng thật.

## 3. Khảo sát chức năng CRM

### 3.1. Quy trình bán hàng (Pipeline)

## 3. Khảo sát các trường thông tin trong CRM

### 3.1. Quy trình bán hàng (Pipeline)

| STT | Tên trường | Mô tả |
|---|---|---|
| 1 | Tên cơ hội | Tên của cơ hội bán hàng. |
| 2 | Khách hàng | Khách hàng liên quan đến cơ hội. |
| 3 | Doanh thu dự kiến | Giá trị doanh thu dự kiến. |
| 4 | Xác suất | Tỷ lệ phần trăm khả năng thành công. |
| 5 | Nhân viên phụ trách | Người chịu trách nhiệm xử lý cơ hội. |
| 6 | Giai đoạn | Giai đoạn hiện tại của cơ hội bán hàng. |

### 3.2. Tab Thông tin bổ sung (Extra Info)

**A. Nhóm Marketing**

| STT | Tên trường | Mô tả |
|---|---|---|
| 1 | Chiến dịch (Campaign) | Chiến dịch marketing liên quan đến khách hàng. |
| 2 | Phương tiện (Medium) | Kênh tiếp cận khách hàng. |
| 3 | Nguồn (Source) | Nguồn phát sinh khách hàng tiềm năng. |
| 4 | Giới thiệu bởi (Referred By) | Người hoặc đơn vị giới thiệu khách hàng. |

**B. Nhóm Phân tích**

| STT | Tên trường | Mô tả |
|---|---|---|
| 1 | Ngày phân công (Assignment Date) | Ngày khách hàng tiềm năng được phân công xử lý. |
| 2 | Ngày chốt (Closing Date) | Ngày dự kiến hoặc ghi nhận chốt cơ hội. |

### 3.3. Chức năng Mất (Lost)

| STT | Trường thông tin / Lý do | Mô tả |
|---|---|---|
| 1 | Quá đắt | Khách hàng không chấp nhận mức giá. |
| 2 | Chúng ta không có nhân lực/kỹ năng | Không đủ nhân lực hoặc kỹ năng đáp ứng yêu cầu. |
| 3 | Không đủ tồn kho | Không có đủ hàng hóa để đáp ứng nhu cầu. |
| 4 | Ghi chú đóng | Ghi chú bổ sung khi đóng cơ hội. |

**Chức năng:** Khi nhấn nút Mất, hệ thống hiển thị hộp thoại để người dùng chọn lý do mất cơ hội trước khi xác nhận.

### 3.4. Menu Cấu hình

| STT | Tên mục | Chức năng |
|---|---|---|
| 1 | Cài đặt | Thiết lập các tùy chọn của CRM. |
| 2 | Bộ phận sales | Quản lý các đội ngũ bán hàng. |
| 3 | Loại hoạt động | Quản lý các loại hoạt động. |
| 4 | Kế hoạch hoạt động | Thiết lập kế hoạch hoạt động bán hàng. |
| 5 | Thẻ | Quản lý thẻ phân loại. |
| 6 | Lý do mất | Quản lý các lý do cơ hội bán hàng thất bại. |## 3. Khảo sát các trường thông tin trong CRM

### 3.1. Quy trình bán hàng (Pipeline)

| STT | Tên trường | Mô tả |
|---|---|---|
| 1 | Tên cơ hội | Tên của cơ hội bán hàng. |
| 2 | Khách hàng | Khách hàng liên quan đến cơ hội. |
| 3 | Doanh thu dự kiến | Giá trị doanh thu dự kiến. |
| 4 | Xác suất | Tỷ lệ phần trăm khả năng thành công. |
| 5 | Nhân viên phụ trách | Người chịu trách nhiệm xử lý cơ hội. |
| 6 | Giai đoạn | Giai đoạn hiện tại của cơ hội bán hàng. |

### 3.2. Tab Thông tin bổ sung (Extra Info)

**A. Nhóm Marketing**

| STT | Tên trường | Mô tả |
|---|---|---|
| 1 | Chiến dịch (Campaign) | Chiến dịch marketing liên quan đến khách hàng. |
| 2 | Phương tiện (Medium) | Kênh tiếp cận khách hàng. |
| 3 | Nguồn (Source) | Nguồn phát sinh khách hàng tiềm năng. |
| 4 | Giới thiệu bởi (Referred By) | Người hoặc đơn vị giới thiệu khách hàng. |

**B. Nhóm Phân tích**

| STT | Tên trường | Mô tả |
|---|---|---|
| 1 | Ngày phân công (Assignment Date) | Ngày khách hàng tiềm năng được phân công xử lý. |
| 2 | Ngày chốt (Closing Date) | Ngày dự kiến hoặc ghi nhận chốt cơ hội. |

### 3.3. Chức năng Mất (Lost)

| STT | Trường thông tin / Lý do | Mô tả |
|---|---|---|
| 1 | Quá đắt | Khách hàng không chấp nhận mức giá. |
| 2 | Chúng ta không có nhân lực/kỹ năng | Không đủ nhân lực hoặc kỹ năng đáp ứng yêu cầu. |
| 3 | Không đủ tồn kho | Không có đủ hàng hóa để đáp ứng nhu cầu. |
| 4 | Ghi chú đóng | Ghi chú bổ sung khi đóng cơ hội. |

**Chức năng:** Khi nhấn nút Mất, hệ thống hiển thị hộp thoại để người dùng chọn lý do mất cơ hội trước khi xác nhận.

### 3.4. Menu Cấu hình

| STT | Tên mục | Chức năng |
|---|---|---|
| 1 | Cài đặt | Thiết lập các tùy chọn của CRM. |
| 2 | Bộ phận sales | Quản lý các đội ngũ bán hàng. |
| 3 | Loại hoạt động | Quản lý các loại hoạt động. |
| 4 | Kế hoạch hoạt động | Thiết lập kế hoạch hoạt động bán hàng. |
| 5 | Thẻ | Quản lý thẻ phân loại. |
| 6 | Lý do mất | Quản lý các lý do cơ hội bán hàng thất bại. |

## 4. Dữ liệu thử nghiệm

Đã tạo hai cơ hội bán hàng giả lập để kiểm tra giao diện Pipeline:

| Tên cơ hội | Doanh thu dự kiến | Xác suất |
|---|---:|---:|
| [TEST-KAN-7] Khách hàng A | 10.000.000 VND | 50% |
| [TEST-KAN-7] Khách hàng B | 20.000.000 VND | 70% |

Dữ liệu trên chỉ phục vụ mục đích khảo sát và kiểm thử giao diện CRM.

## 5. Hình ảnh minh họa

Các ảnh chụp màn hình được lưu trong thư mục `docs/images/`:

1. `01-pipeline.png` – Giao diện Pipeline.
2. `02-thong-tin-bo-sung.png` – Tab Thông tin bổ sung.
3. `03-hop-thoai-nut-mat.png` – Hộp thoại Đánh dấu là mất.
4. `04-menu-cau-hinh.png` – Menu Cấu hình.

## 6. Kết luận

Đã cài đặt và truy cập được Odoo 19.0, kích hoạt ứng dụng CRM và khảo sát các trường thông tin chính trên Pipeline, tab Thông tin bổ sung, chức năng Mất và menu Cấu hình. Các thông tin được ghi nhận nhằm phục vụ việc tìm hiểu cấu trúc và chức năng CRM trên Odoo 19.0.
