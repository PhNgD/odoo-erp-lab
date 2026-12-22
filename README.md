# odoo-erp-lab

Odoo 19.0 ERP lab with Docker Compose and custom addons

## Mục tiêu
Repo thực hành Odoo 19.0 Community + PostgreSQL 15 bằng Docker Compose và addon tùy chỉnh.

## Cách chạy trên máy
1. Mở sẵn Docker Desktop (chờ báo Engine running màu xanh).
2. Tải file docker-compose.yml bỏ vào thư mục dự án (nên đặt tên không dấu, ví dụ D:\odoo-erp-lab).
3. Mở thư mục đó -> bấm thanh địa chỉ (hoặc Alt + D) -> gõ cmd -> Enter.
4. Nếu đã từng chạy bản cũ, gõ: docker compose down (không thêm -v).
5. Gõ: docker compose up -d rồi chờ vài phút cho máy tải.
6. Mở cửa sổ ẩn danh vào http://localhost:8069, tạo database mới và cài ứng dụng CRM.

## Git quản lý
- Mã addon, file cấu hình mẫu, tài liệu và test.
- Không đưa mật khẩu thật, Master Password, file môi trường cá nhân hoặc dữ liệu nhạy cảm lên Git (kho đang để Public).
