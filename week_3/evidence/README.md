# Minh chứng Tuần 3 - Ngày 1 (Trương Gia Kiệt - `24110032`)

Thư mục lưu **5 ảnh chụp thực tế duy nhất** (không trùng tên/trùng nội dung) trên **AWS Management Console (`Account ID: 2065-2065-5652`, Region `us-east-1`)** và giao diện Web App chạy thật trên Elastic Beanstalk.

| Tệp ảnh | Mô tả minh chứng |
| :--- | :--- |
| [`s3_block_public_access.png`](./s3_block_public_access.png) | Tab **Permissions** của S3 Bucket `206520655652-attendance-payroll-payslips-us-east-1` xác nhận `Block all public access: On`. |
| [`rds_sg_inbound_5432.png`](./rds_sg_inbound_5432.png) | Inbound rules của `RDSSecurityGroup` (`sg-05b3d92371ca46cf8`) xác nhận chỉ mở `PostgreSQL (TCP 5432)` từ `sg-0192b6f931bea44dd`. |
| [`e2e_hr_add_employee_kms.png`](./e2e_hr_add_employee_kms.png) | Thêm mới nhân viên `NV003` (`Le Thi Hoa`) trực tiếp trên URL Elastic Beanstalk kết nối RDS thật, hiển thị MST & STK giải mã qua AWS KMS. |
| [`e2e_leave_approved.png`](./e2e_leave_approved.png) | Kiểm thử thật luồng gửi đơn nghỉ phép `ANNUAL` của `NV002` và HR duyệt trạng thái `APPROVED` trên URL Elastic Beanstalk. |
| [`rds_stopped_day1.png`](./rds_stopped_day1.png) | Trạng thái **Stop temporarily** (`Stopping`) của `attendance-payroll-db` cuối buổi Ngày 1 để bảo toàn ngân sách Learner Lab. |
