# Hướng dẫn triển khai Amazon RDS (PostgreSQL) - Tuần 2

## 1. Thông số cấu hình Amazon RDS
- **DB Instance Identifier:** `attendance-payroll-db`
- **Engine:** PostgreSQL (`db.t3.micro`, 20 GB `gp3` <= 100 GB)
- **Mạng:** Private Subnets (`DBSubnetGroup` từ Stack Tuần 1), `PubliclyAccessible = No`, `RDSSecurityGroup` (chỉ mở TCP `5432` từ `WebAppSecurityGroup`).
- **Bảo mật:** Bật `StorageEncrypted = True` sử dụng Customer Managed Key (`alias/AttendancePayroll-kms-key`).
- **Tags:** `Project=AttendancePayroll`, `Owner=24110069_24110032`.

## 2. Cách khởi tạo và nạp dữ liệu
1. Chạy `.\create-rds.ps1` (sau khi đã bật AWS Learner Lab và có Stack Tuần 1).
2. Copy `Endpoint.Address` trả về điền vào biến môi trường `DB_HOST` trên Elastic Beanstalk.
3. Vì RDS nằm trong Private Subnet (không truy cập thẳng từ Internet), khi ứng dụng Web trên Elastic Beanstalk khởi động, mô-đun `services/db.py` sẽ tự động kiểm tra và chạy `schema-week1.sql` cùng `seed-sample-data.sql` nếu bảng chưa tồn tại.
4. Cuối buổi test, chạy `.\stop-rds.ps1` để tạm dừng RDS, tránh trừ hết ngân sách Learner Lab.
