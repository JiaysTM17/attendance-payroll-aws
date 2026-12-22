# Minh chứng triển khai Tuần 3 (`us-east-1`, Account ID: `2065-2065-5652`)

Thư mục lưu bộ ảnh chụp minh chứng thực tế duy nhất (không trùng tên, không trùng nội dung) trên **AWS Management Console (`Account ID: 2065-2065-5652`, Region `us-east-1`)** và giao diện Web Application chạy thật trên Elastic Beanstalk.

## 1. Minh chứng Kiểm thử Tích hợp, Bảo mật & CloudWatch Alarm RDS (Trương Gia Kiệt - `24110032`)

| Tệp ảnh | Mô tả minh chứng |
| :--- | :--- |
| [`s3_block_public_access.png`](./s3_block_public_access.png) | Tab **Permissions** của S3 Bucket `206520655652-attendance-payroll-payslips-us-east-1` xác nhận `Block all public access: On`. |
| [`rds_sg_inbound_5432.png`](./rds_sg_inbound_5432.png) | Inbound rules của `RDSSecurityGroup` (`sg-05b3d92371ca46cf8`) xác nhận chỉ mở `PostgreSQL (TCP 5432)` từ `sg-0192b6f931bea44dd`. |
| [`e2e_hr_add_employee_kms.png`](./e2e_hr_add_employee_kms.png) | Thêm mới nhân viên `NV003` (`Le Thi Hoa`) trực tiếp trên URL Elastic Beanstalk kết nối RDS thật, hiển thị MST & STK giải mã qua AWS KMS. |
| [`e2e_leave_approved.png`](./e2e_leave_approved.png) | Kiểm thử thật luồng gửi đơn nghỉ phép `ANNUAL` của `NV002` và HR duyệt trạng thái `APPROVED` trên URL Elastic Beanstalk. |
| [`rds_stopped_audit.png`](./rds_stopped_audit.png) | Trạng thái **Stop temporarily** (`Stopping`) của `attendance-payroll-db` cuối phiên làm việc để bảo toàn ngân sách Learner Lab. |
| [`cw_alarm_rds_high_cpu.png`](./cw_alarm_rds_high_cpu.png) | CloudWatch Alarm `AttendancePayroll-RDS-HighCPU` (`AWS/RDS`, `CPUUtilization >= 80%`, trạng thái `OK`) gắn hành động gửi thông báo tới SNS Topic `AttendancePayroll-notifications`. |
| [`cw_alarm_rds_triggered.png`](./cw_alarm_rds_triggered.png) | Lịch sử kiểm thử `set-alarm-state` (`OK -> In alarm -> OK`) sau khi cấp quyền KMS cho `cloudwatch.amazonaws.com`, xác nhận `Successfully executed action` tới SNS Topic `AttendancePayroll-notifications`. |
| [`cw_alarm_rds_sns_email.png`](./cw_alarm_rds_sns_email.png) | Email cảnh báo thật từ AWS Notifications (`AttendancePayroll-RDS-HighCPU`, `OK -> ALARM`) gửi về hộp thư `24110032@student.hcmute.edu.vn` qua SNS Topic `AttendancePayroll-notifications`. |
