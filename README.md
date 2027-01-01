# Attendance and Payroll System for Small Enterprises (Group: Domain Apps)

- **Mã học phần:** Cloud Computing (Đợt 2 - HK1 2026-2027)
- **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng
- **Thành viên nhóm:**
  1. **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
  2. **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)
- **Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`Account ID: 206520655652`, `LabRole` / `LabInstanceProfile`)
- **Thẻ quản lý tài nguyên (Tags):** `Project: AttendancePayroll` | `Owner: 24110069_24110032`

Mỗi tuần có thư mục riêng ở cấp repository để giảng viên theo dõi báo cáo tiến độ, mã nguồn, hạ tầng IaC, worklog và ảnh minh chứng thực tế trên AWS Console.

## Cấu trúc thư mục

| Thư mục / Tệp | Nội dung chính | Trạng thái |
| :--- | :--- | :---: |
| [`docs/data-schema.md`](docs/data-schema.md) | Mô tả lược đồ dữ liệu dùng chung (7 bảng PostgreSQL trên Amazon RDS) và quy tắc tính lương cấu hình được. | Hoàn thành |
| [`week_1/`](week_1/) | **Tuần 1:** Nghiên cứu dịch vụ AWS, thiết kế kiến trúc/VPC/ERD, triển khai hạ tầng nền (CloudFormation, VPC, S3 SSE-KMS, KMS, SNS, `LabRole`), gắn Tags, kèm worklog và 09 ảnh minh chứng AWS Console. | Hoàn thành |
| [`week_2/`](week_2/) | **Tuần 2:** Triển khai Amazon RDS PostgreSQL, phát triển Web App trên Elastic Beanstalk (RBAC HR/Employee) và AWS Lambda tạo phiếu lương PDF lưu S3 (`SSE-KMS`) + thông báo SNS (`Confirmed`), kèm worklog và 20 ảnh minh chứng. | Hoàn thành |
| [`week_3/`](week_3/) | **Tuần 3:** Kiểm thử tích hợp khép kín, rà soát bảo mật KMS/S3/RDS, giám sát Amazon CloudWatch (Logs, 3 Alarms nối SNS, Dashboard), đóng gói IaC CloudFormation (`CREATE_COMPLETE`) và 3 script PowerShell tự động hóa, kèm worklog (9.5 giờ/người) và 18 ảnh minh chứng duy nhất. | Hoàn thành |
| [`week_4/`](week_4/) | **Tuần 4:** Kiểm thử tổng thể (`6/6 + 2/2`, 17 bước E2E), quay Video Demo (`06:56 <= 10 phút`), thống kê Cost Explorer cuối kỳ (`$11.30 USD <= $50 USD`), dọn/dừng tài nguyên (`cleanup-final.ps1`), báo cáo tổng kết Phase 1 + định hướng Phase 2–3 & nghiên cứu `payroll data security`, kèm worklog (9.5 giờ/người) và 15 ảnh minh chứng duy nhất. | Hoàn thành |

## Lộ trình thực hiện 4 tuần (Phase 1)
- **Tuần 1:** Nghiên cứu dịch vụ, thiết kế kiến trúc, vẽ sơ đồ, dựng hạ tầng nền (`VPC`, `Subnets`, `Security Groups`, `S3`, `KMS`, `SNS`, `LabRole`) và gắn Tags.
- **Tuần 2:** Triển khai RDS, phát triển và triển khai các tính năng cốt lõi (Web App, Lambda PDF, S3, SNS) và kiểm thử từng thành phần.
- **Tuần 3:** Tích hợp hoàn chỉnh, bảo mật (KMS), giám sát (CloudWatch) và tự động hóa/IaC.
- **Tuần 4:** Kiểm thử tổng thể, tối ưu chi phí, thu thập minh chứng, dọn dẹp tài nguyên, viết báo cáo tổng kết và quay video demo (tối đa 10 phút).
