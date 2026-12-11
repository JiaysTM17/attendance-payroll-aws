# Phân công và Nhật ký công việc - Tuần 1

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
- **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
- **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Thời gian thực hiện:** 06/12/2026 - 11/12/2026 (`UTC+07:00`)  
**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`Account: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Phân công nhiệm vụ Tuần 1

| Nhóm công việc | Người phụ trách | Nội dung thực hiện chi tiết | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Nghiên cứu dịch vụ AWS, Kiến trúc, IaC & Hạ tầng nền** | Tạ Thùy Phương Vy (`24110069`) | Nghiên cứu chuyên sâu Elastic Beanstalk/ECS, VPC, S3, SNS, KMS, CloudWatch, IAM `LabRole`; thiết kế kiến trúc tổng quan & quy hoạch VPC trên Draw.io; viết CloudFormation template `foundation-week1.yaml`, script triển khai/dọn dẹp; triển khai lên AWS Learner Lab, chụp 09 ảnh minh chứng AWS Console và tổng hợp báo cáo Tuần 1. | [`1-services-research.md`](./docs/1-services-research.md), [`iac/`](./iac/), [`evidence/`](./evidence/) |
| **Thiết kế CSDL, Nghiệp vụ tính lương & Repo GitHub** | Trương Gia Kiệt (`24110032`) | Nghiên cứu Amazon RDS (PostgreSQL), AWS Lambda (xuất PDF) và bảo mật dữ liệu bảng lương bằng KMS; thiết kế mô hình ERD 7 bảng trên Draw.io; viết `schema-week1.sql`, dữ liệu mô phỏng `seed-sample-data.sql` và truy vấn kiểm thử; viết tài liệu đặc tả CSDL/lương, trang chủ `README.md` và quản lý cấu trúc repository GitHub. | [`2-architecture-and-data.md`](./docs/2-architecture-and-data.md), [`database/`](./database/), [`data-schema.md`](../docs/data-schema.md) |

---

## 2. Nhật ký công việc chi tiết (Định mức tối thiểu 8.0 giờ/người/tuần)

### 2.1. Tạ Thùy Phương Vy (`24110069`) - Tổng: 10.0 giờ

| Phiên / Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| Ngày 1 (06/12/2026) | 2.0 giờ | Đọc và phân tích đề tài Phase 1, thống nhất phạm vi 4 tuần và các ràng buộc AWS Learner Lab (`us-east-1`, `LabRole`, giới hạn EC2 `nano`–`large`, EBS <= 100GB). | [`docs/0-plan.md`](./docs/0-plan.md) |
| Ngày 2 (07/12/2026) | 2.5 giờ | Nghiên cứu tài liệu AWS Elastic Beanstalk, ECS, VPC, S3, SNS, KMS, CloudWatch; phân tích so sánh để chốt chọn Elastic Beanstalk và cấu hình Lambda chạy ngoài VPC. | [`docs/1-services-research.md`](./docs/1-services-research.md) |
| Ngày 3 (08/12/2026) | 2.0 giờ | Thiết kế kiến trúc tổng quan phân tầng hướng sự kiện, quy hoạch mạng VPC `10.0.0.0/16` (2 Public + 2 Private Subnets trên 2 AZs) và vẽ 02 sơ đồ trên Draw.io Desktop. | [`So_Do_Kien_Truc_AWS.png`](./diagrams/So_Do_Kien_Truc_AWS.png), [`So_Do_Mang_VPC.png`](./diagrams/So_Do_Mang_VPC.png) |
| Ngày 4 (09/12/2026) | 2.0 giờ | Xây dựng CloudFormation template `foundation-week1.yaml` (gắn tag `Project`/`Owner`, bổ sung `AllowSNSServiceUseOfKey`), kịch bản `setup-foundation.ps1` và `cleanup-foundation.ps1`. | [`iac/foundation-week1.yaml`](./iac/foundation-week1.yaml), [`iac/setup-foundation.ps1`](./iac/setup-foundation.ps1) |
| Ngày 5 (11/12/2026) | 1.5 giờ | Triển khai Stack `attendance-payroll-week1-foundation` lên tài khoản AWS Learner Lab (`206520655652`), kiểm tra từng dịch vụ trên AWS Console, chụp 09 ảnh minh chứng và tổng hợp báo cáo Tuần 1. | [`README.md`](./README.md), [`evidence/`](./evidence/) |

### 2.2. Trương Gia Kiệt (`24110032`) - Tổng: 9.5 giờ

| Phiên / Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| Ngày 1 (06/12/2026) | 1.5 giờ | Cùng Trưởng nhóm phân tích nghiệp vụ quản lý nhân viên, chấm công, nghỉ phép; thống nhất sử dụng dữ liệu mô phỏng và bộ quy tắc tính lương cấu hình được. | [`docs/0-plan.md`](./docs/0-plan.md) |
| Ngày 2 (07/12/2026) | 2.0 giờ | Nghiên cứu Amazon RDS (PostgreSQL), AWS Lambda (kết xuất phiếu lương PDF) và phương án mã hóa trường nhạy cảm (`tax_code_encrypted`, `bank_account_encrypted`) bằng AWS KMS. | [`docs/data-schema.md`](../docs/data-schema.md) |
| Ngày 3 (08/12/2026) | 2.5 giờ | Thiết kế mô hình thực thể kết hợp (ERD) gồm 7 bảng chuẩn hóa, xác định khóa chính/khóa ngoại/ràng buộc duy nhất và vẽ sơ đồ ERD hoàn chỉnh trên Draw.io Desktop. | [`So_Do_ERD_CSDL.png`](./diagrams/So_Do_ERD_CSDL.png) |
| Ngày 4 (09/12/2026) | 2.0 giờ | Viết mã nguồn SQL `schema-week1.sql` (kèm `ON CONFLICT DO NOTHING` cho `payroll_rules`), tệp dữ liệu mô phỏng `seed-sample-data.sql` và truy vấn kiểm thử `verify-queries.sql`. | [`database/schema-week1.sql`](./database/schema-week1.sql), [`database/seed-sample-data.sql`](./database/seed-sample-data.sql) |
| Ngày 5 (11/12/2026) | 1.5 giờ | Viết tài liệu đặc tả CSDL & công thức tính lương, xây dựng trang chủ `README.md` cho repository GitHub, kiểm tra xác minh trên AWS Learner Lab và tổng hợp khai báo công cụ AI. | [`README.md`](../README.md), [`docs/2-architecture-and-data.md`](./docs/2-architecture-and-data.md) |
