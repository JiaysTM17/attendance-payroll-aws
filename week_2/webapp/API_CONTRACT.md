# Giao ước API Backend & Lambda (Tuần 2)

Tài liệu này giúp **Vy** (Frontend + Elastic Beanstalk + AWS Lambda) tích hợp trực tiếp với **Backend API của Kiệt** (`app.py`).

## 1. Tài khoản mẫu mặc định (khi DB khởi tạo lần đầu)
- **HR:** `hr.demo@smallbiz.local` / Mật khẩu: `123456`
- **Nhân viên:** `bao.tq@smallbiz.local` / Mật khẩu: `123456`

## 2. Danh sách API Endpoints cho Frontend
- `GET /health` -> Kiểm tra trạng thái Elastic Beanstalk (`200 OK`).
- `POST /api/auth/login` (JSON: `{email, password}`), `POST /api/auth/logout`, `GET /api/auth/me`
- `GET /api/departments`
- `GET /api/employees`, `POST /api/employees`, `PUT /api/employees/<employee_id>` *(Chỉ `HR`)*
- `POST /api/attendance/checkin`, `POST /api/attendance/checkout`, `GET /api/attendance`
- `POST /api/leaves`, `GET /api/leaves`, `PUT /api/leaves/<leave_id>/decision` (`{status: "APPROVED" | "REJECTED"}`)
- `GET /api/payroll/rules`, `PUT /api/payroll/rules/<rule_id>`
- `GET /api/payroll/runs`, `POST /api/payroll/run` (`{pay_month, pay_year}`), `POST /api/payroll/<run_id>/finalize`
- `GET /api/payslips`, `GET /api/payslips/<payslip_id>/download` -> trả về `{download_url}` (S3 Pre-signed URL).

## 3. JSON Payload Backend gửi sang AWS Lambda (để Vy viết hàm Lambda)
Khi HR gọi `POST /api/payroll/<run_id>/finalize`, Backend sẽ invoke hàm Lambda với payload:
```json
{
  "payslip_id": 1,
  "employee_code": "NV002",
  "full_name": "Tran Quoc Bao",
  "email": "bao.tq@smallbiz.local",
  "pay_month": 12,
  "pay_year": 2026,
  "working_days": 22.0,
  "overtime_hours": 1.5,
  "gross_salary": 22187500.0,
  "social_insurance": 2310000.0,
  "personal_income_tax": 437750.0,
  "net_salary": 19439750.0,
  "s3_bucket": "206520655652-attendance-payroll-payslips-us-east-1",
  "sns_topic_arn": "arn:aws:sns:us-east-1:206520655652:AttendancePayroll-notifications"
}
```
Hàm Lambda cần trả về JSON:
```json
{
  "s3_bucket": "206520655652-attendance-payroll-payslips-us-east-1",
  "s3_object_key": "payslips/2026-12/NV002.pdf"
}
```
