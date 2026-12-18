# Kế hoạch Tuần 3 — Tích hợp hoàn chỉnh, bảo mật KMS, giám sát CloudWatch và IaC

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
1. **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
2. **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab (`Account ID: 206520655652`, Region `us-east-1`, `LabRole` / `LabInstanceProfile`)  
**Tags:** `Project: AttendancePayroll` | `Owner: 24110069_24110032`

---

## 1. Mục tiêu trọng tâm Tuần 3
Theo lộ trình 4 tuần của đề tài, Tuần 3 tập trung vào: **Integration, security, monitoring (CloudWatch), and automation/IaC where applicable**:
- **Tích hợp khép kín toàn bộ hệ thống:** Đảm bảo luồng end-to-end từ Web App trên Elastic Beanstalk -> Amazon RDS PostgreSQL -> AWS Lambda (xuất PDF) -> Amazon S3 (`SSE-KMS`) -> Amazon SNS Email (`Confirmed`) -> Pre-signed URL SigV4 hoạt động ổn định, không lỗi.
- **Bảo mật nâng cao (AWS KMS & Dữ liệu nhạy cảm):** Rà soát mã hóa dữ liệu nhạy cảm (`tax_code_encrypted`, `bank_account_encrypted` trong RDS bằng AWS KMS; `SSE-KMS` trên S3; biến môi trường an toàn trên Elastic Beanstalk, không hardcode mật khẩu trong mã nguồn).
- **Giám sát hệ thống (Amazon CloudWatch):**
  - Thu thập Log của Web App Elastic Beanstalk và AWS Lambda (`attendance-payroll-pdf-generator`) trên CloudWatch Logs.
  - Tạo **CloudWatch Alarms** (ví dụ: cảnh báo `Lambda Errors >= 1`, `RDS CPUUtilization` hoặc `EB 5xx`) gắn thông báo tới SNS Topic `AttendancePayroll-notifications`.
  - Tạo **CloudWatch Dashboard** theo dõi các chỉ số chính của Elastic Beanstalk, RDS và Lambda.
- **Tự động hóa / IaC (CloudFormation):** Chuẩn hóa lại các template CloudFormation và script triển khai/dọn dẹp tự động (`setup` / `stop` / `cleanup`) để tái lập nhanh toàn bộ hạ tầng Tuần 1-2-3 trên AWS Learner Lab.

## 2. Dự kiến phân công Tuần 3
- **Tạ Thùy Phương Vy (`24110069`):** Cấu hình CloudWatch Logs, CloudWatch Alarms (kết nối SNS) và CloudWatch Dashboard cho Elastic Beanstalk/Lambda; chuẩn hóa IaC CloudFormation phần ứng dụng/giám sát; tổng hợp báo cáo và minh chứng Tuần 3.
- **Trương Gia Kiệt (`24110032`):** Kiểm tra bảo mật KMS cho dữ liệu nhân viên trên RDS và S3; cấu hình CloudWatch Alarms cho Amazon RDS (`attendance-payroll-db`); chuẩn hóa script tự động hóa bật/tắt tài nguyên tiết kiệm ngân sách và cập nhật `worklog-week-3.md`.
