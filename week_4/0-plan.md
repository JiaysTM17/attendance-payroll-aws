# Kế hoạch Tuần 4 — Kiểm thử tổng thể, Tối ưu chi phí, Dọn dẹp tài nguyên và Tổng kết Demo

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
1. **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
2. **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab (`Account ID: 206520655652`, Region `us-east-1`, `LabRole` / `LabInstanceProfile`)  
**Tags:** `Project: AttendancePayroll` | `Owner: 24110069_24110032`

---

## 1. Mục tiêu trọng tâm Tuần 4
Theo lộ trình 4 tuần của đề tài (Phase 1), Tuần 4 tập trung vào: **Overall testing, cost optimization, resource cleanup, and writing the report and demo**:
- **Kiểm thử tổng thể toàn bộ hệ thống (End-to-End):** Bật lại RDS `attendance-payroll-db`, kiểm tra đầy đủ mọi kịch bản cho cả `HR` và `EMPLOYEE` trên Elastic Beanstalk -> RDS -> Lambda -> S3 (`SSE-KMS`) -> SNS Email -> CloudWatch Logs/Alarms/Dashboard.
- **Tối ưu chi phí & Thống kê ngân sách Learner Lab:** Đối chiếu chi phí cuối kỳ trên AWS Billing / Cost Explorer (đảm bảo an toàn trong hạn mức `$50` credit), kiểm tra và dọn dẹp các tài nguyên phát sinh không còn sử dụng (`Stop`/`Delete` Elastic Beanstalk, RDS, S3 test artifacts, CloudFormation stacks) theo đúng quy định sau khi quay demo.
- **Hoàn thiện báo cáo tổng kết Phase 1 & Định hướng Phase 2–3:** Tổng hợp báo cáo hoàn chỉnh (kèm sơ đồ kiến trúc, bảng chi phí, kết quả kiểm thử và khai báo AI minh bạch), chuẩn bị tài liệu trả lời vấn đáp cho từng cấu hình/đoạn mã.
- **Quay video demo (tối đa 10 phút):** Trình bày kiến trúc, luồng chạy thực tế trên AWS Console & Web App, bảo mật KMS, giám sát CloudWatch và triển khai IaC CloudFormation.

## 2. Dự kiến phân công Tuần 4
- **Tạ Thùy Phương Vy (`24110069`):** Kiểm thử tổng thể giao diện Web App/Lambda/CloudWatch, thu thập ảnh minh chứng cuối kỳ + bảng thống kê chi phí, tổng hợp báo cáo tổng kết Tuần 4 (`week_4/README.md`) và ghép kịch bản/video demo (<= 10 phút).
- **Trương Gia Kiệt (`24110032`):** Kiểm thử tổng thể Backend/RDS/KMS, chạy kịch bản dọn dẹp tài nguyên (`cleanup` / `stop` RDS/EB) sau khi quay demo, đối chiếu toàn bộ commit hash trên GitHub và hoàn thiện `worklog-week-4.md`.
