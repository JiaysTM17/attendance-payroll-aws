# Báo cáo Kiểm thử Tích hợp & Rà soát Bảo mật (Tuần 3)

**Người thực hiện:** Trương Gia Kiệt (`24110032`)  
**Môi trường đối chiếu:** AWS Academy Learner Lab (`Account ID: 206520655652`, Region `us-east-1`)  
**Tags tài nguyên:** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Kết quả rà soát bảo mật hạ tầng AWS Console (`2065-2065-5652`)

1. **Amazon S3 (`206520655652-attendance-payroll-payslips-us-east-1`):**
   - **Block public access (bucket settings):** Đã xác minh bật **`Block all public access: On`** (chặn toàn bộ truy cập công khai).
   - **Mã hóa & Phiên bản:** Bật mặc định `SSE-KMS` với khóa `arn:aws:kms:us-east-1:206520655652:key/771d837f-7111-48a6-9711-552fc9f2c28d` và `Versioning: Enabled`.
   - **Pre-signed URL:** Sinh qua `boto3` cấu hình `signature_version="s3v4"` (thời hạn `300s`).
   - Minh chứng: [`s3_block_public_access.png`](../evidence/s3_block_public_access.png)
2. **Amazon RDS (`attendance-payroll-db`) & Security Group (`sg-05b3d92371ca46cf8`):**
   - **Truy cập mạng:** `Publicly accessible: No`, đặt trong 2 Private Subnets (`attendance-payroll-week1-foundation-dbsubnetgroup-ljnde8ii4cr2`).
   - **Inbound rules (`sg-05b3d92371ca46cf8`):** Chỉ có đúng `1` rule cho phép `PostgreSQL (TCP 5432)` từ nguồn **`sg-0192b6f931bea44dd`** (`WebAppSecurityGroup`), không mở `0.0.0.0/0`.
   - Minh chứng: [`rds_sg_inbound_5432.png`](../evidence/rds_sg_inbound_5432.png)
3. **Rà soát bí mật trên GitHub Repository (`attendance-payroll-aws`):**
   - Quét toàn bộ tệp mã nguồn và tài liệu (`ASIA*`, `AKIA*`, `aws_secret_access_key`, `aws_session_token`, mật khẩu RDS): **0 phát hiện lộ thông tin nhạy cảm (`Secret scan hits: []`)**.
   - Toàn bộ tài nguyên đều dùng `LabRole` / `LabInstanceProfile`, không tạo mới IAM User/Role.

---

## 2. Kiểm thử mã hóa KMS & Các luồng tích hợp nghiệp vụ

1. **Kiểm chứng mã hóa trường nhạy cảm (`services/kms_service.py`):**
   - Khi tạo nhân viên mới (`NV003`, `tax_code="8034567890"`, `bank_account="19039998887771"`), dữ liệu lưu trực tiếp trong bảng `employees` là bản mã (không phải plaintext) và chỉ được giải mã khi vai trò `HR` truy vấn `GET /api/employees`.
2. **Kiểm thử đầy đủ các luồng nghiệp vụ & phân quyền RBAC:**
   - **Nhân viên (`bao.tq@smallbiz.local`):** Check-in -> Check-out (`worked_hours=8.0`, `overtime_hours=1.5`) -> Gửi đơn nghỉ phép (`ANNUAL`, `2026-12-24` đến `2026-12-25`). Xác nhận tài khoản `EMPLOYEE` bị chặn `403 Forbidden` khi gọi `GET /api/employees` hoặc `PUT /api/leaves/<id>/decision`.
   - **HR (`hr.demo@smallbiz.local`):** Duyệt đơn nghỉ phép (`APPROVED`), thêm nhân viên `NV003` (KMS), cập nhật `payroll_rules`, chạy & chốt bảng lương `12/2026` (`FINALIZED`).
   - Kết quả chạy kiểm thử tự động: **`ALL E2E + RBAC + KMS CIPHERTEXT CHECKS PASSED!`** (cùng bộ unit test Backend `6/6 pass`).
3. **Kiểm thử trực tiếp trên URL Elastic Beanstalk thật sau khi Rebuild environment:**
   - Sau khi thực hiện **Actions -> Rebuild environment** trên `attendance-payroll-env` (`e-gmi5titdy7`), đường dẫn `http://attendance-payroll-env.eba-2rcvnnje.us-east-1.elasticbeanstalk.com/health` trả **`200 OK`** (`{"service":"attendance-payroll-webapp","status":"ok"}`).
   - Đã thực hiện chạy thật toàn bộ các luồng trên URL Elastic Beanstalk nối với RDS `attendance-payroll-db`: `bao.tq` Check-in -> Check-out (`8.0 giờ`, `1.5 giờ OT`) -> gửi đơn nghỉ phép `ANNUAL` (`2026-12-24` đến `2026-12-25`); `hr.demo` duyệt đơn nghỉ phép (`APPROVED`), thêm mới nhân viên `NV003` (`Le Thi Hoa`) mã hóa & giải mã KMS thật trên AWS (`8034567890` / `19039998887771`) và lưu quy tắc tính lương.
   - Minh chứng: [`e2e_leave_approved.png`](../evidence/e2e_leave_approved.png) và [`e2e_hr_add_employee_kms.png`](../evidence/e2e_hr_add_employee_kms.png).

---

## 3. Quản lý chi phí cuối phiên
- Đã thực hiện **Stop temporarily** cho `attendance-payroll-db` ngay sau khi hoàn tất kiểm thử tích hợp & rà soát bảo mật trên AWS Console (`Status: Stopping` -> `Stopped temporarily`).
- Minh chứng: [`rds_stopped_audit.png`](../evidence/rds_stopped_audit.png)
