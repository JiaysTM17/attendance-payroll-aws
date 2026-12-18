# Tuần 2 — Triển khai các tính năng cốt lõi trên AWS và kiểm thử thành phần

**Thời gian thực hiện:** 14/12/2026 - 15/12/2026  
**Thành viên nhóm:**
1. **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
2. **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab (`Account ID: 206520655652`, tài khoản dùng chung của nhóm: `voclabs/user5723536=24110032@student.hcmute.edu.vn`)  
**Region:** `us-east-1` (N. Virginia)  
**Tags:** `Project: AttendancePayroll` | `Owner: 24110069_24110032`

---

## 1. Tài liệu & Mã nguồn Tuần 2

- **Kịch bản Amazon RDS PostgreSQL:** [`rds/create-rds.ps1`](./rds/create-rds.ps1), [`rds/stop-rds.ps1`](./rds/stop-rds.ps1), [`rds/README.md`](./rds/README.md)
- **Mã nguồn Web Application (Backend Flask + Frontend Bootstrap/JS + Cấu hình EB):**
  - Backend API & Services: [`webapp/app.py`](./webapp/app.py), [`webapp/config.py`](./webapp/config.py), [`webapp/services/`](./webapp/services/), [`webapp/API_CONTRACT.md`](./webapp/API_CONTRACT.md)
  - Frontend Web: [`webapp/templates/index.html`](./webapp/templates/index.html), [`webapp/static/css/style.css`](./webapp/static/css/style.css), [`webapp/static/js/app.js`](./webapp/static/js/app.js)
  - Elastic Beanstalk config & hướng dẫn: [`webapp/Procfile`](./webapp/Procfile), [`webapp/.ebextensions/01_python.config`](./webapp/.ebextensions/01_python.config), [`eb/README.md`](./eb/README.md)
- **Mã nguồn AWS Lambda (Xuất PDF + S3 SSE-KMS + SNS):** [`lambda/lambda_function.py`](./lambda/lambda_function.py), [`lambda/build_package.ps1`](./lambda/build_package.ps1), [`lambda/test_event.json`](./lambda/test_event.json), [`lambda/test_lambda.py`](./lambda/test_lambda.py)
- **Minh chứng AWS Console:** [`evidence/README.md`](./evidence/README.md)
- **Nhật ký công việc Tuần 2 (Vy 8.5 giờ, Kiệt 8.5 giờ):** [`worklog-week-2.md`](./worklog-week-2.md)
- **Nhật ký công việc Tuần 2 (Vy 10.0 giờ, Kiệt 10.0 giờ):** [`worklog-week-2.md`](./worklog-week-2.md)
- **Kế hoạch Tuần 3:** [`week_3/0-plan.md`](../week_3/0-plan.md)
---

## 2. Kết quả triển khai và kiểm thử thành phần

### 2.1. Amazon RDS PostgreSQL (`us-east-1`)
- Đã khởi tạo thành công DB Instance `attendance-payroll-db` (`db.t3.micro`, PostgreSQL `18.3`, `20 GiB gp3`) trong Private Subnets (`attendance-payroll-week1-foundation-dbsubnetgroup-ljnde8ii4cr2`), `Publicly accessible: No`, gắn Security Group `sg-05b3d92371ca46cf8`, mã hóa **AWS KMS** (`AttendancePayroll-kms-key`) và gắn đủ 3 tag quản lý.
- **Endpoint:** `attendance-payroll-db.ciktmgz5afwt.us-east-1.rds.amazonaws.com:5432`
- Đã chụp đầy đủ 4 ảnh minh chứng trên AWS Console (`rds_databases_list.png`, `rds_connectivity_security.png`, `rds_configuration_kms.png`, `rds_tags.png`) và chạy `stop-rds.ps1` tạm dừng DB sau phiên làm việc để tiết kiệm credit Learner Lab.

### 2.2. Web Application (Flask Backend + Frontend UI)
- Đã triển khai bản gộp (Backend Flask + Frontend Bootstrap/JS) lên Elastic Beanstalk (`e-gmi5titdy7`, `Python 3.12 AL2023`, `Single instance`, `LabRole` / `LabInstanceProfile`, Public Subnets `subnet-0666235711ceacca3` & `subnet-0227c751ddc074cfd`, Security Group `sg-0192b6f931bea44dd`), đạt trạng thái **`Health: Green`** (`Running version: v2`).
- **Domain URL:** `http://attendance-payroll-env.eba-2rcvnnje.us-east-1.elasticbeanstalk.com/`
- Đã kiểm thử thực tế end-to-end trên URL Elastic Beanstalk: tự động khởi tạo 7 bảng + dữ liệu mẫu trên RDS thật, đăng nhập RBAC (`HR` / `EMPLOYEE`), hiển thị nhân viên giải mã KMS (`MST`/`STK`), chấm công Check-in, chạy và chốt bảng lương `12/2026` (`FINALIZED`), và tải phiếu lương PDF qua Pre-signed URL chuẩn **SigV4** (`signature_version="s3v4"`).
- Unit test Backend (`test_backend.py`) đạt **6/6 tests pass**.

### 2.3. AWS Lambda (PDF + S3 + SNS)
- Đã tạo và triển khai hàm `attendance-payroll-pdf-generator` (`Python 3.12`, `LabRole`, ngoài VPC, `256 MB`, Timeout `30s`) kèm gói `fpdf==1.7.2`.
- Chạy Test Event (`testPayslip`) thành công (`Execution result: succeeded`), xuất tệp `payslips/2026-12/NV002.pdf` lên S3 Bucket `206520655652-attendance-payroll-payslips-us-east-1` với mã hóa **`SSE-KMS`**.
- Đã tạo Email Subscription (`24110032@student.hcmute.edu.vn`) trên SNS Topic `AttendancePayroll-notifications`, xác nhận trạng thái **`Confirmed`** và nhận thành công email thông báo phiếu lương thật (`[AttendancePayroll] Phieu luong 12/2026 - NV002`).
- Unit test Lambda (`test_lambda.py`) đạt **2/2 tests pass**.
---

## 3. Bước tiếp theo (Deploy tích hợp trên AWS Console)
- Đóng gói `payslip_lambda.zip` bằng `lambda/build_package.ps1`, tạo hàm `attendance-payroll-pdf-generator` trên AWS Lambda (`LabRole`, ngoài VPC) và xác nhận Email Subscription (`Confirmed`) trên SNS Topic `AttendancePayroll-notifications`.
- Tạo môi trường Elastic Beanstalk (`Single instance`, `LabRole`/`LabInstanceProfile`, Public Subnets, `WebAppSecurityGroup`), cấu hình biến môi trường trỏ tới RDS Endpoint, bật lại RDS và chụp ảnh minh chứng kiểm thử end-to-end lưu vào `week_2/evidence/`.
