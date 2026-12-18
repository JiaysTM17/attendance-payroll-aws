# Tuần 2 — Triển khai các tính năng cốt lõi trên AWS và kiểm thử thành phần

**Thời gian thực hiện:** 14/12/2026 - 15/12/2026  
**Thành viên nhóm:**
1. **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
2. **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab (`Account ID: 206520655652`)  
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
---

## 2. Kết quả triển khai và kiểm thử thành phần

### 2.1. Amazon RDS PostgreSQL (`us-east-1`)
- Đã khởi tạo thành công DB Instance `attendance-payroll-db` (`db.t3.micro`, PostgreSQL `18.3`, `20 GiB gp3`) trong Private Subnets (`attendance-payroll-week1-foundation-dbsubnetgroup-ljnde8ii4cr2`), `Publicly accessible: No`, gắn Security Group `sg-05b3d92371ca46cf8`, mã hóa **AWS KMS** (`AttendancePayroll-kms-key`) và gắn đủ 3 tag quản lý.
- **Endpoint:** `attendance-payroll-db.ciktmgz5afwt.us-east-1.rds.amazonaws.com:5432`
- Đã chụp đầy đủ 4 ảnh minh chứng trên AWS Console (`rds_databases_list.png`, `rds_connectivity_security.png`, `rds_configuration_kms.png`, `rds_tags.png`) và chạy `stop-rds.ps1` tạm dừng DB sau phiên làm việc để tiết kiệm credit Learner Lab.

### 2.2. Web Application (Flask Backend + Frontend UI)
- Backend API đáp ứng đầy đủ phân quyền **RBAC (`HR` / `EMPLOYEE`)**, quản lý nhân viên kèm mã hóa KMS cho MST/STK, chấm công check-in/check-out, gửi & duyệt đơn nghỉ phép, cấu hình `payroll_rules`, tính lương Gross/BHXH/Thuế TNCN 7 bậc/Net, gọi Lambda xuất PDF và cấp **S3 Pre-signed URL**.
- Kiểm thử đơn vị Backend (`test_backend.py`) đạt **6/6 tests pass**, đồng thời đã kiểm thử ghép Frontend (`/` trả HTML `200 OK`, `/static/css/style.css`, `/static/js/app.js`, `/health`).

### 2.3. AWS Lambda (PDF + S3 + SNS)
- Hàm `lambda_function.py` sử dụng `fpdf` để tạo phiếu lương PDF chuẩn định dạng, gọi `s3.put_object` với `ServerSideEncryption="aws:kms"` và gọi `sns.publish` gửi thông báo.
- Kiểm thử đơn vị (`test_lambda.py`) xác nhận sinh tệp PDF hợp lệ và gọi đúng API S3/SNS.

---

## 3. Bước tiếp theo (Deploy tích hợp trên AWS Console)
- Đóng gói `payslip_lambda.zip` bằng `lambda/build_package.ps1`, tạo hàm `attendance-payroll-pdf-generator` trên AWS Lambda (`LabRole`, ngoài VPC) và xác nhận Email Subscription (`Confirmed`) trên SNS Topic `AttendancePayroll-notifications`.
- Tạo môi trường Elastic Beanstalk (`Single instance`, `LabRole`/`LabInstanceProfile`, Public Subnets, `WebAppSecurityGroup`), cấu hình biến môi trường trỏ tới RDS Endpoint, bật lại RDS và chụp ảnh minh chứng kiểm thử end-to-end lưu vào `week_2/evidence/`.
