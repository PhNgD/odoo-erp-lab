# KHẢO SÁT ODOO 19.0 – CRM

## 1. Mục tiêu
Cài đặt và khảo sát ứng dụng CRM trên Odoo 19.0 theo cấu hình Docker do nhóm cung cấp. Ghi nhận các trường thông tin và chức năng có sẵn trong CRM.

## 2. Môi trường cài đặt
- Phiên bản: Odoo 19.0.
- Phương thức cài đặt: Docker Compose.
- Địa chỉ truy cập: http://localhost:8069
- Ứng dụng khảo sát: CRM.
- Dữ liệu thử nghiệm: Các cơ hội khách hàng giả lập, không sử dụng dữ liệu khách hàng thật.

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

## 4. Dữ liệu thử nghiệm

Đã tạo hai cơ hội bán hàng giả lập để kiểm tra giao diện Pipeline:

| Tên cơ hội | Doanh thu dự kiến | Xác suất |
|---|---:|---:|
| [TEST-KAN-7] Khách hàng A | 10.000.000 VND | 50% |
| [TEST-KAN-7] Khách hàng B | 20.000.000 VND | 70% |

Dữ liệu trên chỉ phục vụ mục đích khảo sát và kiểm thử giao diện CRM.

## 5. Yêu cầu khai thác Lead

### 5.1. Tổng quan chức năng Lead

Lead (Khách hàng tiềm năng) là chức năng trong ứng dụng CRM của Odoo 19.0, được sử dụng để tiếp nhận, lưu trữ và quản lý thông tin của những khách hàng có khả năng phát sinh nhu cầu mua sản phẩm hoặc sử dụng dịch vụ của doanh nghiệp.

Trong hệ thống khảo sát, chức năng **Lead / Tạo Lead đã được bật sẵn**. Người dùng có thể tạo Lead mới để lưu thông tin khách hàng, theo dõi quá trình liên hệ, ghi chú nội dung trao đổi và quản lý các hoạt động chăm sóc khách hàng.

### 5.2. Các trường thông tin khi tạo Lead

Khi tạo Lead mới, hệ thống cung cấp các trường thông tin phục vụ việc lưu trữ dữ liệu liên hệ và thông tin bổ sung của khách hàng.

| STT | Tên trường | Tên tiếng Anh | Mô tả |
|---|---|---|---|
| 1 | Trang web | Website | Lưu địa chỉ website của khách hàng hoặc doanh nghiệp, hỗ trợ nhân viên tìm hiểu thêm thông tin về khách hàng. |
| 2 | Điện thoại | Phone | Lưu số điện thoại liên hệ của khách hàng, phục vụ việc gọi điện và trao đổi trực tiếp. |
| 3 | Thuộc tính 1 | Thuộc tính 1 | Trường thông tin bổ sung được hiển thị trên biểu mẫu Lead, phục vụ nhu cầu lưu trữ dữ liệu theo cấu hình hệ thống. |

### 5.3. Các khu vực chức năng trên giao diện Lead

Ngoài các trường nhập liệu, giao diện Lead còn có các khu vực hỗ trợ nhân viên trao đổi, ghi nhận thông tin và theo dõi quá trình xử lý khách hàng.

| STT | Khu vực | Chức năng | Mục đích sử dụng |
|---|---|---|---|
| 1 | Gửi tin | Hỗ trợ trao đổi và gửi thông tin liên quan đến khách hàng. | Theo dõi nội dung trao đổi và hỗ trợ quá trình chăm sóc khách hàng. |
| 2 | Ghi chú | Lưu lại nội dung trao đổi, nhu cầu và những thông tin quan trọng của khách hàng. | Giúp nhân viên nắm bắt tình hình và thông tin cần thiết khi xử lý Lead. |
| 3 | Hoạt động | Theo dõi, lên lịch và quản lý các công việc cần thực hiện đối với Lead. | Hỗ trợ quản lý tiến độ chăm sóc và hạn chế bỏ sót công việc. |

### 5.4. Quy trình khai thác Lead

Quy trình khai thác Lead trên Odoo 19.0 được thực hiện theo các bước sau:

1. **Truy cập Lead:** Mở ứng dụng CRM và truy cập chức năng Lead.
2. **Tạo Lead mới:** Chọn chức năng Tạo Lead để mở biểu mẫu nhập thông tin khách hàng tiềm năng.
3. **Nhập thông tin:** Điền các thông tin liên hệ như Trang web, Điện thoại và các trường bổ sung.
4. **Ghi nhận nội dung:** Sử dụng khu vực Ghi chú để lưu lại nhu cầu và thông tin quan trọng của khách hàng.
5. **Trao đổi với khách hàng:** Sử dụng khu vực Gửi tin để thực hiện trao đổi và theo dõi nội dung liên hệ.
6. **Theo dõi hoạt động:** Sử dụng khu vực Hoạt động để lên lịch gọi điện, gửi email hoặc thực hiện các công việc tiếp theo.
7. **Quản lý Lead:** Theo dõi và cập nhật thông tin khách hàng tiềm năng. Khi Lead đủ điều kiện, người dùng có thể chuyển đổi Lead thành cơ hội bán hàng để tiếp tục quản lý trên Pipeline.

### 5.5. Nhận xét và đánh giá

Qua quá trình khảo sát, chức năng Lead trong Odoo 19.0 hỗ trợ doanh nghiệp tiếp nhận và quản lý thông tin khách hàng tiềm năng trước khi chuyển đổi thành cơ hội bán hàng.

Các trường Trang web và Điện thoại giúp lưu trữ thông tin liên hệ. Bên cạnh đó, các khu vực Gửi tin, Ghi chú và Hoạt động hỗ trợ nhân viên trao đổi, ghi nhận thông tin và theo dõi quá trình chăm sóc khách hàng.

Việc tích hợp chức năng Lead với CRM giúp tập trung dữ liệu khách hàng trên cùng một hệ thống, hỗ trợ nhân viên bán hàng quản lý công việc và theo dõi quá trình phát triển từ khách hàng tiềm năng thành cơ hội kinh doanh.
## 6. Hình ảnh minh họa

Các ảnh chụp màn hình được lưu trong thư mục `docs/images/`:

1. `01-pipeline.png` – Giao diện Pipeline.
2. `02-thong-tin-bo-sung.png` – Tab Thông tin bổ sung.
3. `03-hop-thoai-nut-mat.png` – Hộp thoại Đánh dấu là mất.
4. `04-menu-cau-hinh.png` – Menu Cấu hình.

## 7. Kết luận

Đã cài đặt và truy cập được Odoo 19.0, kích hoạt ứng dụng CRM và khảo sát các trường thông tin chính trên Pipeline, tab Thông tin bổ sung, chức năng Mất và menu Cấu hình. Các thông tin được ghi nhận nhằm phục vụ việc tìm hiểu cấu trúc và chức năng CRM trên Odoo 19.0.
