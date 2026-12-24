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
| [`rds_stopped_final.png`](./rds_stopped_final.png) | Xác nhận cuối tuần `attendance-payroll-db` giữ nguyên trạng thái `Stopped temporarily` sau khi hoàn tất rà soát tài nguyên và kiểm tra chi phí Learner Lab. |

## 2. Minh chứng Giám sát Amazon CloudWatch (Tạ Thùy Phương Vy - `24110069`)

| Tệp ảnh | Mô tả minh chứng |
| :--- | :--- |
| [`cloudwatch_logs_lambda.png`](./cloudwatch_logs_lambda.png) | CloudWatch Logs Log Group `/aws/lambda/attendance-payroll-pdf-generator` (stream `2026/12/17/[$LATEST]955faa58013d44c1b0d1cc8...`) hiển thị log thực thi Lambda xuất phiếu lương PDF (`INIT_START`, `START/END/REPORT RequestId`). |
| [`eb_log_streaming_enabled.png`](./eb_log_streaming_enabled.png) | Cấu hình **Logging** trên Elastic Beanstalk `attendance-payroll-env` xác nhận `Instance log streaming: Enabled` về `/aws/elasticbeanstalk/attendance-payroll-env` (`Retention: 7 days`, `Lifecycle: Delete logs upon termination`). |
| [`cloudwatch_logs_eb.png`](./cloudwatch_logs_eb.png) | Log stream `i-0b080022b7e01c3a5` trong Log Group `/aws/elasticbeanstalk/attendance-payroll-env/var/log/web.stdout.log` hiển thị chi tiết log `gunicorn 23.0.0` / Flask đổ về CloudWatch Logs. |
| [`cw_alarms_all_ok.png`](./cw_alarms_all_ok.png) | Danh sách 3 CloudWatch Alarms (`AttendancePayroll-Lambda-Errors`, `AttendancePayroll-EB-HighCPU`, `AttendancePayroll-RDS-HighCPU`) trên `us-east-1` ở trạng thái `OK` và `Actions enabled`. |
| [`cw_alarm_lambda_triggered.png`](./cw_alarm_lambda_triggered.png) | Kiểm thử kích hoạt `set-alarm-state` sang `In alarm` cho `AttendancePayroll-Lambda-Errors` (`Errors >= 1`) gửi cảnh báo qua SNS Topic `AttendancePayroll-notifications`. |
| [`cw_alarm_lambda_sns_email.png`](./cw_alarm_lambda_sns_email.png) | Email cảnh báo thật từ AWS Notifications (`AttendancePayroll-Lambda-Errors`, `OK -> ALARM`) gửi qua SNS Topic `AttendancePayroll-notifications` về hộp thư nhận thông báo của nhóm. |
| [`cw_dashboard.png`](./cw_dashboard.png) | CloudWatch Dashboard `AttendancePayroll-Dashboard` hiển thị đầy đủ 3 nhóm chỉ số của AWS Lambda (`attendance-payroll-pdf-generator`), Amazon RDS (`attendance-payroll-db`) và Elastic Beanstalk EC2 (`i-03d82959ae5b7d5df`). |
| [`cfn_stack_week3_outputs.png`](./cfn_stack_week3_outputs.png) | CloudFormation Stack `attendance-payroll-week3-iac` đạt trạng thái `CREATE_COMPLETE` và hiển thị đầy đủ `Outputs (8)` (`RDSEndpoint`, `LambdaFunctionArn`, `DashboardName`, các Alarm) trước khi dọn stack test. |
| [`aws_billing_week3.png`](./aws_billing_week3.png) | Màn hình Cost Explorer (`Account ID: 2065-2065-5652`) ghi nhận chi phí tháng `12/2026` đến thời điểm tổng kết Tuần 3 là `$3.92` USD (`EC2-Instances: $1.36`, `VPC: $1.26`, `RDS: $0.83`, `KMS: $0.36`, `EC2-Other: $0.11`). |
