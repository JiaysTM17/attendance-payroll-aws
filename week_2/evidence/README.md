# Minh chứng triển khai Tuần 2 - Phần của Trương Gia Kiệt (`24110032`)

Thư mục lưu ảnh chụp thực tế trên **AWS Management Console (`Account ID: 206520655652`, Region `us-east-1`)** và kết quả kiểm thử dữ liệu RDS / API end-to-end khi ghép cùng Elastic Beanstalk của Vy.

| Tệp ảnh | Mô tả minh chứng |
| :--- | :--- |
| [`rds_databases_list.png`](./rds_databases_list.png) | Danh sách RDS Databases hiển thị `attendance-payroll-db` trạng thái `Available`, Engine `PostgreSQL`, Region/AZ `us-east-1b` và Account ID `2065-2065-5652`. |
| [`rds_connectivity_security.png`](./rds_connectivity_security.png) | Tab **Connectivity & security** hiển thị Endpoint `attendance-payroll-db.ciktmgz5afwt.us-east-1.rds.amazonaws.com`, Port `5432`, VPC `AttendancePayroll-vpc`, Private Subnet group, `Publicly accessible: No` và Security Group `sg-05b3d92371ca46cf8`. |
| [`rds_configuration_kms.png`](./rds_configuration_kms.png) | Tab **Configuration** xác nhận `DB instance ID: attendance-payroll-db`, `Engine version: 18.3`, `db.t3.micro`, `Storage: 20 GiB (gp3)`, `Encryption: Enabled` với KMS Key `AttendancePayroll-kms-key`. |
| [`rds_tags.png`](./rds_tags.png) | Tab **Tags** xác nhận gắn đủ 3 thẻ quản lý: `Project = AttendancePayroll`, `Owner = 24110069_24110032`, `Name = attendance-payroll-db`. |
| [`e2e_rds_employees_kms.png`](./e2e_rds_employees_kms.png) | Kiểm thử đọc dữ liệu mẫu đã khởi tạo trên RDS thật qua API `/api/employees` trên Elastic Beanstalk, hiển thị MST và STK đã giải mã bằng AWS KMS. |
| [`e2e_attendance_checkin.png`](./e2e_attendance_checkin.png) | Kiểm thử API chấm công `/api/attendance/checkin` và `/api/attendance` ghi/đọc trực tiếp trên RDS PostgreSQL (`2026-12-16`, `2026-12-17`). |
| [`e2e_payroll_finalized.png`](./e2e_payroll_finalized.png) | Kiểm thử API cấu hình quy tắc lương, chạy tính lương tháng `12/2026` và chốt lương (`FINALIZED`) kích hoạt Lambda của Vy. |
| [`e2e_payslip_presigned.png`](./e2e_payslip_presigned.png) | Kiểm thử API `/api/payslips` và `/api/payslips/<id>/download` (đã sửa SigV4 `s3v4` cho Pre-signed URL trên đối tượng SSE-KMS). |
