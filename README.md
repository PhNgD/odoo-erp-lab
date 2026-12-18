# odoo-erp-lab

Odoo 18.0 ERP lab with Docker Compose and custom addons

## Mục tiêu
Repo thực hành Odoo 18.0 Community + PostgreSQL 15 bằng Docker Compose và addon tùy chỉnh.

## Cách chạy trên máy
1. Mở sẵn Docker Desktop (chờ báo Engine running màu xanh).
2. Tạo thư mục tên không dấu (ví dụ D:\odoo-erp-lab) và bỏ file docker-compose.yml vào trong.
3. Mở thư mục đó -> bấm thanh địa chỉ -> gõ cmd -> Enter.
4. Gõ lệnh: docker compose up -d rồi chờ vài phút cho máy tải.
5. Mở trình duyệt vào http://localhost:8069 và cài ứng dụng CRM.

## Git quản lý
- Mã addon, file cấu hình mẫu, tài liệu và test.
- Không đưa mật khẩu thật, file môi trường cá nhân hoặc dữ liệu nhạy cảm lên Git (kho đang để Public).
