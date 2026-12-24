# Phân công và Nhật ký công việc - Tuần 3

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
- **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
- **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`Account: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Phân công nhiệm vụ Tuần 3

| Nhóm công việc | Người phụ trách | Nội dung thực hiện | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Kiểm thử tích hợp, Bảo mật KMS, CloudWatch Alarm RDS & Scripts** | Trương Gia Kiệt (`24110032`) | Kiểm thử tích hợp đầy đủ các luồng trên Elastic Beanstalk + RDS, kiểm tra dữ liệu mã hóa KMS trong DB, rà soát bảo mật S3/RDS/GitHub; cấu hình CloudWatch Alarm cho RDS; viết phần RDS trong IaC CloudFormation và các kịch bản PowerShell tự động hóa. | [`docs/integration-and-security-audit.md`](./docs/integration-and-security-audit.md), [`evidence/README.md`](./evidence/README.md) |
| **Giám sát CloudWatch (Logs, Alarms, Dashboard), IaC & Tổng hợp báo cáo** | Tạ Thùy Phương Vy (`24110069`) | Kiểm tra CloudWatch Logs (Lambda) và bật Instance log streaming cho Elastic Beanstalk; cấu hình CloudWatch Alarms (Lambda/EB) nối SNS và dựng CloudWatch Dashboard; hoàn thiện IaC CloudFormation (`platform-monitoring-week3.yaml`) và tổng hợp `week_3/README.md`. | [`evidence/README.md`](./evidence/README.md) |

---

## 2. Nhật ký công việc chi tiết

### 2.1. Trương Gia Kiệt (`24110032`)

| Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| `21/12/2026` | 2.5 giờ | Khởi động lại RDS `attendance-payroll-db`, kiểm tra cấu hình `Block all public access: On` trên S3 và Inbound rules của `RDSSecurityGroup` (`sg-05b3d92371ca46cf8` chỉ nhận TCP `5432` từ `sg-0192b6f931bea44dd`); rà soát toàn bộ repo GitHub không để lộ khóa bí mật; Rebuild lại Elastic Beanstalk (`200 OK /health`) và kiểm thử trực tiếp trên URL EB + RDS các luồng Check-out OT `1.5`, gửi và duyệt đơn nghỉ phép (`APPROVED`), thêm nhân viên `NV003` mã hóa/giải mã KMS thật, lưu `payroll_rules`, kiểm tra RBAC `403` và bản mã trong DB; Stop RDS cuối buổi; viết báo cáo `integration-and-security-audit.md` và chụp 5 ảnh minh chứng duy nhất. | [`docs/integration-and-security-audit.md`](./docs/integration-and-security-audit.md), [`evidence/README.md`](./evidence/README.md) |
| `22/12/2026` | 2.5 giờ | Tạo CloudWatch Alarm `AttendancePayroll-RDS-HighCPU` (`AWS/RDS`, `CPUUtilization >= 80%`, `DBInstanceIdentifier = attendance-payroll-db`) kết nối SNS Topic `AttendancePayroll-notifications` với đầy đủ Tags `Project`/`Owner`; phát hiện và xử lý lỗi thiếu quyền KMS bằng cách bổ sung statement `AllowCloudWatchAlarmsUseOfKey` vào Key Policy `771d837f-7111-48a6-9711-552fc9f2c28d`; chạy `set-alarm-state` sang `ALARM` xác nhận `Successfully executed action` gửi SNS, nhận email cảnh báo thật và đưa lại về `OK`; kiểm tra RDS giữ nguyên `Stopped temporarily`; bổ sung 3 ảnh minh chứng duy nhất và cập nhật tài liệu, nhật ký. | [`docs/integration-and-security-audit.md`](./docs/integration-and-security-audit.md), [`evidence/cw_alarm_rds_high_cpu.png`](./evidence/cw_alarm_rds_high_cpu.png), [`evidence/cw_alarm_rds_triggered.png`](./evidence/cw_alarm_rds_triggered.png), [`evidence/cw_alarm_rds_sns_email.png`](./evidence/cw_alarm_rds_sns_email.png) |
| `22/12/2026` (Chiều) | 2.5 giờ | Viết phần `AWS::RDS::DBInstance` trong [`iac/platform-monitoring-week3.yaml`](./iac/platform-monitoring-week3.yaml) (nhận `Parameters` từ `Outputs` Stack Tuần 1, không dùng `!ImportValue`, `NoEcho: true` cho `DBPassword`, tham số hóa `ResourceSuffix` tránh `AlreadyExists`); viết 3 kịch bản PowerShell [`validate-and-deploy-week3.ps1`](./scripts/validate-and-deploy-week3.ps1) (tự upload `payslip_lambda.zip` lên S3 trước khi deploy), [`manage-session.ps1`](./scripts/manage-session.ps1) và [`cleanup-week3.ps1`](./scripts/cleanup-week3.ps1); kiểm tra cú pháp YAML/PowerShell không lỗi. | [`iac/platform-monitoring-week3.yaml`](./iac/platform-monitoring-week3.yaml), [`scripts/validate-and-deploy-week3.ps1`](./scripts/validate-and-deploy-week3.ps1), [`scripts/manage-session.ps1`](./scripts/manage-session.ps1), [`scripts/cleanup-week3.ps1`](./scripts/cleanup-week3.ps1) |
| `22/12/2026` (Tối) | 2.0 giờ | Kiểm tra trạng thái cuối tuần qua AWS CLI (`manage-session.ps1` / CloudShell): xác nhận RDS `attendance-payroll-db` đang `Stopped temporarily`, Elastic Beanstalk `attendance-payroll-env` (`Ready`, `Health: Green`, `v3`), cả 3 CloudWatch Alarms ở trạng thái `OK`, stack test `attendance-payroll-week3-iac` đã xóa sạch và chi phí hiện tại trong tháng là `$3.92` USD; chụp ảnh minh chứng duy nhất trạng thái RDS cuối tuần; rà soát toàn bộ mã nguồn/script không chứa mật khẩu hay tệp rác `__pycache__` và hoàn thiện nhật ký `9.5 giờ`. | [`evidence/rds_stopped_final.png`](./evidence/rds_stopped_final.png), [`evidence/README.md`](./evidence/README.md) |
| **Tổng cộng (Kiệt)** | **9.5 giờ** | Nhiệm vụ đã hoàn thành. | - |

### 2.2. Tạ Thùy Phương Vy (`24110069`)

| Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| `21/12/2026` | 2.5 giờ | Kiểm tra Log Group của AWS Lambda (`/aws/lambda/attendance-payroll-pdf-generator`) trên CloudWatch Logs (`us-east-1`); bật **Instance log streaming to CloudWatch Logs** (`Retention: 7 days`, `Lifecycle: Delete logs upon termination`) cho môi trường Elastic Beanstalk `attendance-payroll-env`; kiểm tra log `gunicorn 23.0.0` trong `/aws/elasticbeanstalk/attendance-payroll-env/var/log/web.stdout.log` và log `GET /health` (`200`) trong `nginx/access.log` (stream `i-0b080022b7e01c3a5`) đổ về CloudWatch Logs; xác nhận RDS `attendance-payroll-db` vẫn đang giữ trạng thái `Stopped temporarily`; chụp 3 ảnh minh chứng duy nhất và cập nhật nhật ký công việc Tuần 3. | [`evidence/README.md`](./evidence/README.md), [`evidence/cloudwatch_logs_lambda.png`](./evidence/cloudwatch_logs_lambda.png), [`evidence/eb_log_streaming_enabled.png`](./evidence/eb_log_streaming_enabled.png), [`evidence/cloudwatch_logs_eb.png`](./evidence/cloudwatch_logs_eb.png) |
| `22/12/2026` | 2.5 giờ | Tạo 2 CloudWatch Alarms gồm `AttendancePayroll-Lambda-Errors` (`AWS/Lambda`, `Errors >= 1`) và `AttendancePayroll-EB-HighCPU` (`AWS/EC2`, `CPUUtilization >= 80%`, `InstanceId = i-03d82959ae5b7d5df`) nối SNS Topic `AttendancePayroll-notifications` với đầy đủ Tags `Project`/`Owner`; kiểm thử `set-alarm-state` sang `ALARM` xác nhận `Successfully executed action` gửi SNS, nhận email cảnh báo thật và đưa lại về `OK` (đủ 3 Alarm ở trạng thái `OK`); dựng CloudWatch Dashboard `AttendancePayroll-Dashboard` theo dõi đủ chỉ số Lambda, RDS và Elastic Beanstalk/EC2; kiểm tra RDS giữ nguyên `Stopped temporarily`; bổ sung 4 ảnh minh chứng duy nhất và cập nhật nhật ký công việc. | [`evidence/cw_alarms_all_ok.png`](./evidence/cw_alarms_all_ok.png), [`evidence/cw_alarm_lambda_triggered.png`](./evidence/cw_alarm_lambda_triggered.png), [`evidence/cw_alarm_lambda_sns_email.png`](./evidence/cw_alarm_lambda_sns_email.png), [`evidence/cw_dashboard.png`](./evidence/cw_dashboard.png) |
| `22/12/2026` (Chiều) | 2.5 giờ | Hoàn thiện phần `AWS::Lambda::Function` (`LabRole`, gói `.zip` trên S3), 3 `AWS::CloudWatch::Alarm` (có `Tags`) và `AWS::CloudWatch::Dashboard` (không gắn `Tags`) vào [`iac/platform-monitoring-week3.yaml`](./iac/platform-monitoring-week3.yaml); chạy `validate-template` hợp lệ, đóng gói/upload `payslip_lambda.zip` lên S3 và deploy thử stack `attendance-payroll-week3-iac` đạt `CREATE_COMPLETE` với đầy đủ 8 `Outputs`; chụp ảnh minh chứng duy nhất, chạy xóa stack test (`DELETE_COMPLETE`), xác nhận RDS `attendance-payroll-db` giữ nguyên `stopped` và cập nhật nhật ký công việc. | [`iac/platform-monitoring-week3.yaml`](./iac/platform-monitoring-week3.yaml), [`evidence/cfn_stack_week3_outputs.png`](./evidence/cfn_stack_week3_outputs.png) |
| **Tổng cộng (Vy)** | **7.5 giờ** | Nhiệm vụ đã hoàn thành. | - |
| `22/12/2026` (Tối) | 2.0 giờ | Rà soát toàn bộ `week_3/evidence/` đảm bảo `18/18` ảnh duy nhất không trùng lặp, chụp ảnh Cost Explorer (`$3.92` USD), hoàn thiện [`evidence/README.md`](./evidence/README.md), viết báo cáo tổng hợp [`week_3/README.md`](./README.md) gắn link commit hash cụ thể + khai báo 3 AI (`ChatGPT`, `Claude`, `Gemini`), cập nhật trạng thái `week_3/` trong [`README.md`](../README.md) gốc và hoàn thiện nhật ký `9.5 giờ`. | [`README.md`](./README.md), [`../README.md`](../README.md), [`evidence/aws_billing_week3.png`](./evidence/aws_billing_week3.png) |
| **Tổng cộng (Vy)** | **9.5 giờ** | Nhiệm vụ đã hoàn thành. | - |


