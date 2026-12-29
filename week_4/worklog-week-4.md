# Phân công và Nhật ký công việc - Tuần 4

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
- **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
- **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`Account ID: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Phân công nhiệm vụ Tuần 4

| Nhóm công việc | Người phụ trách | Nội dung thực hiện | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Kiểm thử Backend/RDS/KMS, Tài liệu vấn đáp, Cleanup & Rà soát Git/Bảo mật** | Trương Gia Kiệt (`24110032`) | Khởi động RDS, chạy lại unit test (`6/6 + 2/2`), kiểm thử API/RDS/KMS; viết Mục 1 báo cáo kiểm thử; phối hợp demo RDS/KMS/IaC và soạn tài liệu vấn đáp `oral-exam-qa.md`; viết và chạy `cleanup-final.ps1` sau khi quay xong Video Demo; kiểm tra MD5/SHA-256 ảnh duy nhất, quét bảo mật và đối chiếu `git show --stat`. | [`docs/overall-testing-and-cost-report.md`](./docs/overall-testing-and-cost-report.md), `docs/oral-exam-qa.md`, `scripts/cleanup-final.ps1` |
| **Kiểm thử Web/CloudWatch, Video Demo, Cost Explorer & Báo cáo tổng kết** | Tạ Thùy Phương Vy (`24110069`) | Kiểm thử E2E giao diện Web (`EMPLOYEE`/`HR`) và CloudWatch Dashboard; soạn `demo-script.md` và quay dựng Video Demo (`<= 10 phút`); thống kê Cost Explorer cuối kỳ (`<= 50 USD`); viết `final-report-phase1.md`, `evidence/README.md`, `week_4/README.md`, cập nhật `README.md` gốc và khai báo AI. | `docs/demo-script.md`, `docs/final-report-phase1.md`, `README.md` |

---

## 2. Nhật ký công việc chi tiết

### 2.1. Trương Gia Kiệt (`24110032`)

| Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| `27/12/2026` | 2.5 giờ | Khởi động lại Amazon RDS `attendance-payroll-db` từ `Stopped temporarily` lên `Available`; kiểm tra 3 CloudWatch Alarms (`AttendancePayroll-RDS-HighCPU`, `AttendancePayroll-Lambda-Errors`, `AttendancePayroll-EB-HighCPU`) đều ở trạng thái `OK`; xử lý lỗi EC2 `i-03d5a86168dc794a8` boot trước RDS bằng cách reboot instance khi RDS đã `Available`, đưa Elastic Beanstalk `attendance-payroll-env` (`v3`) về `Health: Green` và `GET /health` trả về `200 OK`; chạy lại bộ unit test (`test_backend.py` `6/6` pass, `test_lambda.py` `2/2` pass); kiểm thử liên hoàn 17 bước (đọc + ghi `POST/PUT`) trên URL AWS thật: tạo/sửa `NV004` mã hóa/giải mã KMS, Check-in/Check-out OT `1.5`, gửi/duyệt đơn nghỉ phép `leave_id=2` (`APPROVED`), chạy và chốt kỳ lương `11/2026` (`run_id=2`) kích hoạt Lambda xuất 4 PDF lên S3 (`SSE-KMS`), publish SNS và tải PDF Pre-signed URL SigV4 (`200 OK`), kiểm tra chặn RBAC `403`; viết Mục 1 của `overall-testing-and-cost-report.md` và lưu 4 ảnh minh chứng duy nhất. | [`docs/overall-testing-and-cost-report.md`](./docs/overall-testing-and-cost-report.md), [`evidence/w4_rds_available_kiet.png`](./evidence/w4_rds_available_kiet.png), [`evidence/w4_cw_alarms_ok_kiet.png`](./evidence/w4_cw_alarms_ok_kiet.png), [`evidence/w4_eb_env_green_kiet.png`](./evidence/w4_eb_env_green_kiet.png), [`evidence/w4_webapp_health_kiet.png`](./evidence/w4_webapp_health_kiet.png) |
| **Tổng cộng tạm tính (Kiệt)** | **2.5 giờ** | Hoàn thành Ngày 1. | - |

### 2.2. Tạ Thùy Phương Vy (`24110069`)

| Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| `27/12/2026` | 2.5 giờ | Đăng nhập URL Web App Elastic Beanstalk (`http://attendance-payroll-env.eba-2rcvnnje.us-east-1.elasticbeanstalk.com/`) với cả vai trò `EMPLOYEE` (`bao.tq@smallbiz.local`: tab Chấm công, Nghỉ phép `APPROVED`, Phiếu lương PDF `11/2026` & `12/2026`) và `HR` (`hr.demo@smallbiz.local`: kiểm tra danh sách nhân viên `NV001`–`NV004` giải mã `MST (KMS)` & `STK (KMS)`, `payroll_rules`, lịch sử đợt lương `FINALIZED`, xác nhận nhận email thông báo SNS thật `[AttendancePayroll] Phieu luong 11/2026 - NV004` và bấm `Tải PDF` sinh Pre-signed URL SigV4 thành công); kiểm tra CloudWatch Logs (`/aws/lambda/attendance-payroll-pdf-generator` stream `2026/12/27` có 4 lượt invoke thành công và `/aws/elasticbeanstalk/attendance-payroll-env` stream `i-03d5a86168dc794a8`) cùng `AttendancePayroll-Dashboard` (khung `1h`, ghi nhận Lambda `4` Invocations, RDS `CPUUtilization`/`FreeStorageSpace`); lưu 6 ảnh minh chứng duy nhất, khởi tạo `week_4/evidence/README.md` (chuẩn `Account ID: 206520655652`, không gạch nối) và cập nhật nhật ký Ngày 1. | [`evidence/README.md`](./evidence/README.md), [`evidence/w4_webapp_employee_payslip_vy.png`](./evidence/w4_webapp_employee_payslip_vy.png), [`evidence/w4_webapp_hr_employees_kms_vy.png`](./evidence/w4_webapp_hr_employees_kms_vy.png), [`evidence/w4_webapp_hr_payslips_vy.png`](./evidence/w4_webapp_hr_payslips_vy.png), [`evidence/w4_cw_logs_lambda_vy.png`](./evidence/w4_cw_logs_lambda_vy.png), [`evidence/w4_cw_dashboard_1h_vy.png`](./evidence/w4_cw_dashboard_1h_vy.png), [`evidence/w4_sns_email_11_2026_vy.png`](./evidence/w4_sns_email_11_2026_vy.png) |
| **Tổng cộng tạm tính (Vy)** | **2.5 giờ** | Hoàn thành Ngày 1. | - |

