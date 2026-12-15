# Triển khai Web App lên AWS Elastic Beanstalk (`us-east-1`)

Tài liệu hướng dẫn cấu hình môi trường **AWS Elastic Beanstalk** (phần phụ trách của **Tạ Thùy Phương Vy - `24110069`**) kết hợp với Backend API và Amazon RDS của **Trương Gia Kiệt (`24110032`)**.

## 1. Thông số cấu hình Elastic Beanstalk (AWS Learner Lab)
- **Region:** `us-east-1`
- **Application name:** `attendance-payroll-app`
- **Environment name:** `attendance-payroll-env`
- **Platform:** `Python 3.11` hoặc `Python 3.12` running on `64bit Amazon Linux 2023`
- **Environment type:** `Single instance (free tier eligible)` — chọn `t3.small` (hoặc `t3.micro`) để không phát sinh phí Application Load Balancer trong Tuần 2.
- **Service access (Rất quan trọng trên Learner Lab):**
  - **Service role:** Chọn `Use an existing service role` -> `LabRole`
  - **EC2 instance profile:** Chọn `LabInstanceProfile`
  - *(Tuyệt đối không chọn Create and use new service role).*
- **Networking & Security:**
  - **VPC:** `vpc-05aefcb28925b1e9a` (`AttendancePayroll-vpc`)
  - **Instance subnets (Public Subnets):** `subnet-0666235711ceacca3` (`us-east-1a`), `subnet-0227c751ddc074cfd` (`us-east-1b`)
  - **Public IP address:** `Activated` (bật Public IP để truy cập URL Web App ở chế độ Single instance)
  - **EC2 security groups:** `sg-0192b6f931bea44dd` (`AttendancePayroll-webapp-sg`)
- **Tags:**
  - `Project = AttendancePayroll`
  - `Owner = 24110069_24110032`

## 2. Biến môi trường (Environment properties)
Cấu hình các biến sau trong mục **Configuration -> Updates, monitoring, and logging -> Environment properties** (tham khảo [`eb-env-vars.example.json`](./eb-env-vars.example.json)):
- `FLASK_SECRET_KEY`: chuỗi bí mật tự đặt (không đẩy giá trị thật lên Git)
- `AWS_REGION`: `us-east-1`
- `USE_SQLITE`: `0`
- `DB_HOST`: `attendance-payroll-db.ciktmgz5afwt.us-east-1.rds.amazonaws.com`
- `DB_PORT`: `5432`
- `DB_NAME`: `attendance_payroll`
- `DB_USER`: `postgres`
- `DB_PASSWORD`: *(mật khẩu RDS lúc khởi tạo, không lưu lên Git)*
- `S3_PAYSLIP_BUCKET`: `206520655652-attendance-payroll-payslips-us-east-1`
- `KMS_KEY_ARN`: `arn:aws:kms:us-east-1:206520655652:key/771d837f-7111-48a6-9711-552fc9f2c28d`
- `SNS_TOPIC_ARN`: `arn:aws:sns:us-east-1:206520655652:AttendancePayroll-notifications`
- `LAMBDA_FUNCTION_NAME`: `attendance-payroll-pdf-generator`
