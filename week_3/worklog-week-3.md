# Nhật ký công việc - Tuần 3

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
- **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
- **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`Account: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Nhật ký thực hiện của Trương Gia Kiệt (`24110032`)

| Phiên / Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| Ngày 1 (21/12/2026) | 2.5 giờ | Bật lại RDS `attendance-payroll-db`, kiểm tra bảo mật S3 (`Block all public access: On`) và Inbound rules của `RDSSecurityGroup` (`sg-05b3d92371ca46cf8` chỉ nhận TCP `5432` từ `sg-0192b6f931bea44dd`); quét toàn bộ repo GitHub không lộ secrets; Rebuild Elastic Beanstalk (`200 OK /health`) và chạy kiểm thử thật trên URL EB + RDS các luồng Check-out OT `1.5`, gửi & duyệt đơn nghỉ phép (`APPROVED`), thêm nhân viên `NV003` mã hóa/giải mã KMS thật, lưu `payroll_rules`, kiểm chứng RBAC `403` và ciphertext DB; Stop RDS cuối buổi; viết `integration-and-security-audit.md` và chụp 5 ảnh minh chứng duy nhất. | [`docs/integration-and-security-audit.md`](./docs/integration-and-security-audit.md), [`evidence/README.md`](./evidence/README.md) |
| **Tổng cộng (tính đến Ngày 1)** | **2.5 giờ** | Hoàn thành 100% đầu việc Ngày 1 (tiếp tục Ngày 2: CloudWatch Alarm RDS). | - |
