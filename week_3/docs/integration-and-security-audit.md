# Báo cáo Kiểm thử Tích hợp & Rà soát Bảo mật (Tuần 3)

**Người thực hiện:** Trương Gia Kiệt (`24110032`)  
**Môi trường đối chiếu:** AWS Academy Learner Lab (`Account ID: 206520655652`, Region `us-east-1`)  
**Tags tài nguyên:** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Kết quả rà soát bảo mật hạ tầng AWS Console (`2065-2065-5652`)

1. **Amazon S3 (`206520655652-attendance-payroll-payslips-us-east-1`):**
   - **Block public access:** Đã kiểm tra và xác nhận bucket đang bật **`Block all public access: On`** để chặn toàn bộ truy cập công khai từ bên ngoài.
   - **Mã hóa & Phiên bản:** Bucket bật sẵn mã hóa mặc định `SSE-KMS` dùng khóa `arn:aws:kms:us-east-1:206520655652:key/771d837f-7111-48a6-9711-552fc9f2c28d` và bật `Versioning: Enabled`.
   - **Pre-signed URL:** Các tệp PDF chỉ cho phép tải qua liên kết tạm sinh bằng `boto3` cấu hình `signature_version="s3v4"` (hết hạn sau `300s`).
   - Minh chứng: [`s3_block_public_access.png`](../evidence/s3_block_public_access.png)

2. **Amazon RDS (`attendance-payroll-db`) & Security Group (`sg-05b3d92371ca46cf8`):**
   - **Truy cập mạng:** DB tắt truy cập công khai (`Publicly accessible: No`), nằm trong 2 Private Subnets (`attendance-payroll-week1-foundation-dbsubnetgroup-ljnde8ii4cr2`).
   - **Inbound rules (`sg-05b3d92371ca46cf8`):** Chỉ mở đúng 1 rule cho cổng `PostgreSQL (TCP 5432)` nhận kết nối từ **`sg-0192b6f931bea44dd`** (`WebAppSecurityGroup`), không mở `0.0.0.0/0`.
   - Minh chứng: [`rds_sg_inbound_5432.png`](../evidence/rds_sg_inbound_5432.png)

3. **Rà soát thông tin nhạy cảm trên GitHub (`attendance-payroll-aws`):**
   - Đã kiểm tra lại toàn bộ mã nguồn, file cấu hình và tài liệu (tìm các chuỗi khóa AWS như `AKIA`/`ASIA`, `aws_secret_access_key`, `aws_session_token`, mật khẩu DB): không có thông tin nhạy cảm nào bị đưa lên repo.
   - Toàn bộ dịch vụ đều dùng `LabRole` / `LabInstanceProfile` theo quy định Learner Lab, không tạo thêm IAM User hay Role mới.

---

## 2. Kiểm thử mã hóa KMS & Các luồng tích hợp nghiệp vụ

1. **Kiểm tra dữ liệu mã hóa KMS (`services/kms_service.py`):**
   - Khi HR tạo nhân viên mới (`NV003`, MST `"8034567890"`, STK `"19039998887771"`), giá trị lưu xuống cột `tax_code_encrypted` và `bank_account_encrypted` trong bảng `employees` là chuỗi đã mã hóa, không lưu dạng chữ thường (plaintext). Dữ liệu chỉ được giải mã khi tài khoản `HR` truy vấn hợp lệ qua API `GET /api/employees`.

2. **Kiểm thử luồng nghiệp vụ & phân quyền RBAC:**
   - **Phía nhân viên (`bao.tq@smallbiz.local`):** Thực hiện Check-in, Check-out (`worked_hours=8.0`, `overtime_hours=1.5`) và gửi đơn xin nghỉ phép (`ANNUAL`, từ `2026-12-24` đến `2026-12-25`). Thử gọi các API quản trị như `GET /api/employees` hoặc `PUT /api/leaves/<id>/decision` bằng tài khoản nhân viên đều bị hệ thống chặn với mã `403 Forbidden`.
   - **Phía HR (`hr.demo@smallbiz.local`):** Duyệt đơn nghỉ phép sang trạng thái `APPROVED`, thêm nhân viên `NV003` (mã hóa KMS), cập nhật quy tắc tính lương (`payroll_rules`), chạy tính lương và chốt bảng lương `12/2026` (`FINALIZED`).
   - Chạy lại bộ unit test `test_backend.py` đạt `6/6` test case, đồng thời xác nhận các luồng E2E, RBAC và lưu bản mã KMS hoạt động đúng.

3. **Kiểm thử trực tiếp trên Elastic Beanstalk nối với RDS thật:**
   - Sau khi thực hiện **Actions -> Rebuild environment** cho `attendance-payroll-env` (`e-gmi5titdy7`), truy cập `/health` trên `http://attendance-payroll-env.eba-2rcvnnje.us-east-1.elasticbeanstalk.com/health` trả về `200 OK` (`{"service":"attendance-payroll-webapp","status":"ok"}`).
   - Đã thao tác kiểm thử đầy đủ trên giao diện web thật kết nối `attendance-payroll-db`: nhân viên `bao.tq` Check-in/Check-out (`8.0 giờ`, `1.5 giờ OT`) và gửi đơn nghỉ phép; `hr.demo` duyệt đơn `APPROVED`, thêm nhân viên `NV003` (`Le Thi Hoa`) giải mã MST/STK qua AWS KMS thật (`8034567890` / `19039998887771`) và lưu cấu hình tính lương.
   - Minh chứng: [`e2e_leave_approved.png`](../evidence/e2e_leave_approved.png) và [`e2e_hr_add_employee_kms.png`](../evidence/e2e_hr_add_employee_kms.png).

---

## 3. Tạm dừng tài nguyên cuối buổi
- Sau khi hoàn tất kiểm thử và chụp ảnh minh chứng, đã bấm **Stop temporarily** cho RDS `attendance-payroll-db` (`Status: Stopping` -> `Stopped temporarily`) để tiết kiệm ngân sách AWS Learner Lab.
- Minh chứng: [`rds_stopped_audit.png`](../evidence/rds_stopped_audit.png)

---

## 4. Giám sát CloudWatch Alarm cho Amazon RDS (`AttendancePayroll-RDS-HighCPU`)

1. **Thông số cấu hình Alarm (`us-east-1`):**
   - **Tên Alarm:** `AttendancePayroll-RDS-HighCPU` (`arn:aws:cloudwatch:us-east-1:206520655652:alarm:AttendancePayroll-RDS-HighCPU`)
   - **Metric theo dõi:** Namespace `AWS/RDS`, Metric `CPUUtilization`, Dimension `DBInstanceIdentifier = attendance-payroll-db`
   - **Ngưỡng cảnh báo:** `Average >= 80%` trong `1` chu kỳ `5 phút` (`300s`), `Treat missing data as notBreaching`
   - **Hành động cảnh báo:** Gửi thông báo tới SNS Topic `arn:aws:sns:us-east-1:206520655652:AttendancePayroll-notifications`
   - **Tags:** `Project = AttendancePayroll` | `Owner = 24110069_24110032`
   - Minh chứng: [`cw_alarm_rds_high_cpu.png`](../evidence/cw_alarm_rds_high_cpu.png)

2. **Xử lý lỗi quyền KMS & Kiểm thử kích hoạt cảnh báo SNS:**
   - Khi thử chuyển trạng thái bằng lệnh `aws cloudwatch set-alarm-state --state-value ALARM`, hệ thống ghi nhận lỗi quyền vì SNS Topic đang bật mã hóa KMS (`771d837f-7111-48a6-9711-552fc9f2c28d`) nhưng Key Policy chưa cấp quyền cho dịch vụ `cloudwatch.amazonaws.com`.
   - Đã cập nhật Default Key Policy trên KMS Key `771d837f-7111-48a6-9711-552fc9f2c28d`, bổ sung statement `AllowCloudWatchAlarmsUseOfKey` cho phép `cloudwatch.amazonaws.com` thực hiện `kms:Decrypt` và `kms:GenerateDataKey*`.
   - Chạy lại `set-alarm-state` sang `ALARM`, tab **History** xác nhận **`Successfully executed action arn:aws:sns:us-east-1:206520655652:AttendancePayroll-notifications`** và hộp thư `24110032@student.hcmute.edu.vn` đã nhận được email cảnh báo thật từ AWS Notifications; sau đó đặt lại trạng thái về `OK` và kiểm tra RDS `attendance-payroll-db` vẫn giữ trạng thái `Stopped temporarily`.
   - Minh chứng: [`cw_alarm_rds_triggered.png`](../evidence/cw_alarm_rds_triggered.png) và [`cw_alarm_rds_sns_email.png`](../evidence/cw_alarm_rds_sns_email.png)

