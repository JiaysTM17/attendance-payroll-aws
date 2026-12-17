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

# Minh chứng triển khai Tuần 2 (`us-east-1`, Account ID: `2065-2065-5652`)

Thư mục lưu toàn bộ **16 ảnh chụp minh chứng thực tế** trên AWS Management Console, Gmail và Web Application chạy thật trên Elastic Beanstalk (tài khoản AWS Academy Learner Lab dùng chung của nhóm: `206520655652`).

## 1. Minh chứng Amazon RDS & Kiểm thử End-to-End (Trương Gia Kiệt - `24110032`)

| Tệp ảnh | Mô tả minh chứng |
| :--- | :--- |
| [`rds_databases_list.png`](./rds_databases_list.png) | Danh sách RDS Databases hiển thị `attendance-payroll-db` trạng thái `Available`, Engine `PostgreSQL`, Region/AZ `us-east-1b` và Account ID `2065-2065-5652`. |
| [`rds_connectivity_security.png`](./rds_connectivity_security.png) | Tab **Connectivity & security** hiển thị Endpoint `attendance-payroll-db.ciktmgz5afwt.us-east-1.rds.amazonaws.com`, Port `5432`, VPC `AttendancePayroll-vpc`, Private Subnet group, `Publicly accessible: No` và Security Group `sg-05b3d92371ca46cf8`. |
| [`rds_configuration_kms.png`](./rds_configuration_kms.png) | Tab **Configuration** xác nhận `DB instance ID: attendance-payroll-db`, `Engine version: 18.3`, `db.t3.micro`, `Storage: 20 GiB (gp3)`, `Encryption: Enabled` với KMS Key `AttendancePayroll-kms-key`. |
| [`rds_tags.png`](./rds_tags.png) | Tab **Tags** xác nhận gắn đủ 3 thẻ quản lý: `Project = AttendancePayroll`, `Owner = 24110069_24110032`, `Name = attendance-payroll-db`. |
| [`e2e_rds_employees_kms.png`](./e2e_rds_employees_kms.png) | Kiểm thử đọc dữ liệu mẫu đã khởi tạo trên RDS thật qua API `/api/employees` trên Elastic Beanstalk, hiển thị MST và STK đã giải mã bằng AWS KMS. |
| [`e2e_attendance_checkin.png`](./e2e_attendance_checkin.png) | Kiểm thử API chấm công `/api/attendance/checkin` và `/api/attendance` ghi/đọc trực tiếp trên RDS PostgreSQL (`2026-12-16`, `2026-12-17`). |
| [`e2e_payroll_finalized.png`](./e2e_payroll_finalized.png) | Kiểm thử API cấu hình quy tắc lương, chạy tính lương tháng `12/2026` và chốt lương (`FINALIZED`) kích hoạt Lambda. |
| [`e2e_payslip_presigned.png`](./e2e_payslip_presigned.png) | Kiểm thử API `/api/payslips` và `/api/payslips/<id>/download` (đã cấu hình SigV4 `s3v4` cho Pre-signed URL trên đối tượng SSE-KMS). |

## 2. Minh chứng Elastic Beanstalk, Lambda, S3 & SNS (Tạ Thùy Phương Vy - `24110069`)

| Tệp ảnh | Mô tả minh chứng |
| :--- | :--- |
| [`lambda_config_labrole.png`](./lambda_config_labrole.png) | Hàm AWS Lambda `attendance-payroll-pdf-generator` chạy bằng `LabRole`, Region `us-east-1`, Account ID `2065-2065-5652`. |
| [`lambda_test_succeeded.png`](./lambda_test_succeeded.png) | Kết quả chạy Test Event trên Lambda Console (`Executing function: succeeded`, trả về `s3_object_key: "payslips/2026-12/NV002.pdf"`, `sns_notified: true`). |
| [`s3_payslip_pdf_kms.png`](./s3_payslip_pdf_kms.png) | Tệp `payslips/2026-12/NV002.pdf` lưu thực tế trong S3 Bucket `206520655652-attendance-payroll-payslips-us-east-1` với mã hóa `SSE-KMS`. |
| [`payslip_pdf_content.jpg`](./payslip_pdf_content.jpg) | Nội dung tệp phiếu lương `NV002.pdf` (`12/2026`) do AWS Lambda kết xuất và lưu trên S3. |
| [`sns_subscription_confirmed.png`](./sns_subscription_confirmed.png) | Trạng thái SNS Subscription (`EMAIL`, `24110032@student...`, Topic `AttendancePayroll-notifications`) đã xác nhận `Confirmed` trên Account `2065-2065-5652`. |
| [`sns_email_received.jpg`](./sns_email_received.jpg) | Email thông báo thật `[AttendancePayroll] Phieu luong 12/2026 - NV002` gửi từ SNS Topic `AttendancePayroll-notifications` (`206520655652`) tới hộp thư sinh viên sau khi `Confirmed`. |
| [`eb_health_v2.png`](./eb_health_v2.png) | Môi trường Elastic Beanstalk `attendance-payroll-env` (`e-gmi5titdy7`, `Python 3.12 AL2023`, `Running version: v2`, `Health: Green`). |
| [`webapp_login.png`](./webapp_login.png) | Giao diện đăng nhập Web App chạy thật trên URL Elastic Beanstalk. |
