# AWS Lambda - Kết xuất phiếu lương PDF, lưu S3 (SSE-KMS) và gửi SNS

Thư mục mã nguồn hàm AWS Lambda (phần phụ trách của **Tạ Thùy Phương Vy - `24110069`**).

## 1. Cấu hình triển khai trên AWS Console (`us-east-1`)
- **Function name:** `attendance-payroll-pdf-generator`
- **Runtime:** `Python 3.12` (hoặc `Python 3.11`)
- **Execution role:** Chọn `Use an existing role` -> **`LabRole`** (không tạo IAM Role mới).
- **Network (VPC):** Để mặc định chạy **ngoài VPC** để gọi trực tiếp API Amazon S3 và Amazon SNS.
- **Timeout:** `30 seconds` | **Memory:** `256 MB`
- **Environment variables:**
  - `S3_PAYSLIP_BUCKET = 206520655652-attendance-payroll-payslips-us-east-1`
  - `SNS_TOPIC_ARN = arn:aws:sns:us-east-1:206520655652:AttendancePayroll-notifications`
  - `KMS_KEY_ARN = arn:aws:kms:us-east-1:206520655652:key/771d837f-7111-48a6-9711-552fc9f2c28d`
- **Tags:** `Project = AttendancePayroll`, `Owner = 24110069_24110032`

## 2. Đóng gói và kiểm thử
- Chạy `.\build_package.ps1` để tạo tệp `payslip_lambda.zip` (đã kèm thư viện `fpdf`) rồi upload lên AWS Lambda.
- Dùng [`test_event.json`](./test_event.json) để chạy Test Event trên Lambda Console và kiểm tra tệp `payslips/2026-12/NV002.pdf` trên S3 cùng email thông báo từ SNS (`Confirmed`).
