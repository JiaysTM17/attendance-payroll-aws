# Tuần 3 — Tích hợp hoàn chỉnh, Bảo mật KMS, Giám sát CloudWatch và Tự động hóa IaC

**Thời gian thực hiện:** 21/12/2026 - 22/12/2026  
**Thành viên nhóm:**
1. **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
2. **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab (`Account ID: 206520655652`, tài khoản dùng chung của nhóm: `voclabs/user5723536=24110032@student.hcmute.edu.vn`)  
**Region:** `us-east-1` (N. Virginia)  
**Tags:** `Project: AttendancePayroll` | `Owner: 24110069_24110032`

---

## 1. Tài liệu, Hạ tầng IaC & Nhật ký Tuần 3

- **Kế hoạch Tuần 3:** [`0-plan.md`](./0-plan.md) (Commit [`13c825e`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/13c825e))
- **Báo cáo kiểm thử tích hợp & bảo mật KMS:** [`docs/integration-and-security-audit.md`](./docs/integration-and-security-audit.md) (Commits [`f3411b2`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/f3411b2), [`f503d36`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/f503d36))
- **Mẫu CloudFormation Tuần 3 (RDS, Lambda, 3 CloudWatch Alarms & Dashboard):** [`iac/platform-monitoring-week3.yaml`](./iac/platform-monitoring-week3.yaml)
- **Kịch bản PowerShell tự động hóa:** [`scripts/validate-and-deploy-week3.ps1`](./scripts/validate-and-deploy-week3.ps1), [`scripts/manage-session.ps1`](./scripts/manage-session.ps1), [`scripts/cleanup-week3.ps1`](./scripts/cleanup-week3.ps1)
- **Bộ ảnh minh chứng AWS Console (18 ảnh duy nhất, không trùng nội dung):** [`evidence/README.md`](./evidence/README.md)
- **Nhật ký công việc Tuần 3 (Vy 9.5 giờ, Kiệt 9.5 giờ):** [`worklog-week-3.md`](./worklog-week-3.md)

---

## 2. Tổng hợp hạng mục triển khai & liên kết Commit Hash

| Hạng mục Tuần 3 | Người phụ trách | Kết quả đạt được | Liên kết / Commit Hash |
| :--- | :--- | :--- | :--- |
| **Kiểm thử tích hợp khép kín & Bảo mật KMS/S3/RDS** | Trương Gia Kiệt (`24110032`) | Xác nhận S3 `Block all public access: On`, RDS SG `sg-05b3d92371ca46cf8` chỉ mở TCP `5432` từ `sg-0192b6f931bea44dd`, kiểm chứng bản mã KMS trong DB, test E2E trên EB (`200 OK /health`, Check-out OT, duyệt nghỉ phép `APPROVED`, thêm `NV003` KMS) và chạy `test_backend.py` đạt `6/6` pass. | [`docs/integration-and-security-audit.md`](./docs/integration-and-security-audit.md) · [`f3411b2`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/f3411b2), [`f503d36`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/f503d36) |
| **CloudWatch Logs (Lambda & Elastic Beanstalk)** | Tạ Thùy Phương Vy (`24110069`) | Kiểm tra Log Group `/aws/lambda/attendance-payroll-pdf-generator` và bật **Instance log streaming: Enabled** (`Retention: 7 days`) trên `attendance-payroll-env`, xác nhận log `gunicorn 23.0.0` (`web.stdout.log`) và `GET /health 200` (`nginx/access.log`) đổ về CloudWatch Logs. | [`evidence/README.md`](./evidence/README.md) · [`a49b63a`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/a49b63a) |
| **CloudWatch Alarm RDS & Xử lý quyền KMS SNS** | Trương Gia Kiệt (`24110032`) | Tạo `AttendancePayroll-RDS-HighCPU` (`CPUUtilization >= 80%`), bổ sung `AllowCloudWatchAlarmsUseOfKey` vào KMS Key Policy `771d837f-7111-48a6-9711-552fc9f2c28d`, test `set-alarm-state` nhận email cảnh báo thật qua SNS và đưa về `OK`. | [`3665d06`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/3665d06), [`00d282e`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/00d282e), [`13becb8`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/13becb8) |
| **CloudWatch Alarms (Lambda/EB) & Dashboard tổng hợp** | Tạ Thùy Phương Vy (`24110069`) | Tạo `AttendancePayroll-Lambda-Errors` (`Errors >= 1`) và `AttendancePayroll-EB-HighCPU` (`CPUUtilization >= 80%`, `i-03d82959ae5b7d5df`) nối SNS, test `ALARM -> OK` nhận email thật; dựng Dashboard `AttendancePayroll-Dashboard` đủ 3 widget (Lambda, RDS, EB/EC2). | [`evidence/cw_alarms_all_ok.png`](./evidence/cw_alarms_all_ok.png), [`evidence/cw_dashboard.png`](./evidence/cw_dashboard.png) · [`085ae9c`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/085ae9c), [`49471a0`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/49471a0) |
| **Đóng gói IaC CloudFormation & Kịch bản PowerShell** | Trương Gia Kiệt & Tạ Thùy Phương Vy | Hoàn thiện [`platform-monitoring-week3.yaml`](./iac/platform-monitoring-week3.yaml) (RDS + Lambda `LabRole` + 3 Alarms + Dashboard) và 3 script PowerShell; chạy `validate-template` hợp lệ, deploy stack test `attendance-payroll-week3-iac` đạt `CREATE_COMPLETE` (`Outputs (8)`) rồi dọn sạch về `DELETE_COMPLETE`. | [`iac/platform-monitoring-week3.yaml`](./iac/platform-monitoring-week3.yaml), [`scripts/`](./scripts/), [`evidence/cfn_stack_week3_outputs.png`](./evidence/cfn_stack_week3_outputs.png) · [`65e0775`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/65e0775), [`e2db765`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/e2db765), [`96750f8`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/96750f8) |
| **Rà soát ảnh duy nhất, Stop RDS & Kiểm soát chi phí** | Trương Gia Kiệt & Tạ Thùy Phương Vy | Đối chiếu đủ `18` ảnh minh chứng duy nhất (không trùng tên/nội dung), xác nhận `attendance-payroll-db` giữ nguyên `Stopped temporarily` và kiểm tra Cost Explorer tháng `12/2026` ở mức `$3.92` USD (an toàn trong hạn mức `$50` Learner Lab). | [`evidence/rds_stopped_final.png`](./evidence/rds_stopped_final.png), [`evidence/aws_billing_week3.png`](./evidence/aws_billing_week3.png) · [`790121f`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/790121f), [`09a0125`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/09a0125), [`774422f`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/774422f), [`9043da7`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/9043da7) |

---

## 3. Khai báo sử dụng công cụ AI (Tuần 3)

Nhóm tuân thủ quy định sử dụng LLM/AI hỗ trợ tham khảo, sinh mã mẫu và gỡ lỗi; toàn bộ tài nguyên đều được triển khai, chạy kiểm thử và thu thập minh chứng trực tiếp trên tài khoản AWS Learner Lab (`206520655652`):

- **ChatGPT (`GPT-6.2 Sol`):**
  - *Phạm vi hỗ trợ:* Tham khảo cấu trúc resource CloudFormation cho `AWS::CloudWatch::Alarm`, `AWS::CloudWatch::Dashboard` (lưu ý không gắn `Tags` trên Dashboard) và cách truyền tham số qua `--parameter-overrides` thay cho `!ImportValue`.
  - *Phần nhóm tự thực hiện & kiểm chứng:* Tự đối chiếu tên `Outputs` của Stack Tuần 1 (`foundation-week1.yaml`), tùy chỉnh `ResourceSuffix: -iac`, tự chạy `validate-template` và deploy kiểm chứng `CREATE_COMPLETE` trên AWS Console.
- **Claude (`Claude Sonnet 5.5`):**
  - *Phạm vi hỗ trợ:* Gợi ý cách viết các kịch bản PowerShell (`validate-and-deploy-week3.ps1`, `manage-session.ps1`, `cleanup-week3.ps1`) tự động đọc `Outputs` và upload `payslip_lambda.zip` lên S3 trước khi deploy, cũng như rà soát cấu trúc báo cáo `integration-and-security-audit.md`.
  - *Phần nhóm tự thực hiện & kiểm chứng:* Tự kiểm tra cú pháp PowerShell trên máy, trực tiếp cấu hình Log streaming cho Elastic Beanstalk và kiểm thử toàn bộ luồng nghiệp vụ trên URL thật.
- **Gemini (`Gemini 4 Hydrogen`):**
  - *Phạm vi hỗ trợ:* Hỗ trợ phân tích nguyên nhân lỗi quyền KMS khi CloudWatch Alarm gọi SNS Topic mã hóa KMS (`CloudWatch Alarms does not have authorization to access the SNS topic encryption key`) và cấu trúc JSON widget cho `AttendancePayroll-Dashboard`.
  - *Phần nhóm tự thực hiện & kiểm chứng:* Tự cập nhật statement `AllowCloudWatchAlarmsUseOfKey` trên KMS Key Policy `771d837f-7111-48a6-9711-552fc9f2c28d`, chạy `set-alarm-state` xác nhận nhận email cảnh báo thật và kiểm tra chi phí trên Cost Explorer.
