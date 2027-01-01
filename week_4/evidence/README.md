# Danh mục Ảnh minh chứng Tuần 4 - Kiểm thử tổng thể, Chi phí & Dọn dẹp

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Tài khoản AWS:** `Account ID: 206520655652` — Region: `us-east-1` (`N. Virginia`)  
**Thành viên phụ trách:** Tạ Thùy Phương Vy (`24110069`) — Trương Gia Kiệt (`24110032`)

---

## 1. Minh chứng Ngày 1 — Kiểm thử giao diện Web App & CloudWatch (Tạ Thùy Phương Vy)

| STT | Tệp ảnh minh chứng | Nội dung kiểm chứng | Ghi chú quy chuẩn |
| :-: | :--- | :--- | :--- |
| 1 | [`w4_webapp_employee_payslip_vy.png`](./w4_webapp_employee_payslip_vy.png) | Giao diện đăng nhập vai trò `EMPLOYEE` (`Tran Quoc Bao - NV002`), tab Phiếu lương PDF hiển thị kỳ `12/2026` & `11/2026` (`FINALIZED`) cùng nút `Tải PDF`. | Duy nhất, không trùng MD5. |
| 2 | [`w4_webapp_hr_employees_kms_vy.png`](./w4_webapp_hr_employees_kms_vy.png) | Giao diện vai trò `HR` (`Nguyen Minh Anh - NV001`), tab Nhân viên hiển thị đủ `NV001`–`NV004` kèm dữ liệu `MST (KMS)` và `STK (KMS)` giải mã thành công từ RDS. | Duy nhất, không trùng MD5. |
| 3 | [`w4_webapp_hr_payslips_vy.png`](./w4_webapp_hr_payslips_vy.png) | Giao diện vai trò `HR`, tab Phiếu lương PDF hiển thị 6 phiếu lương `FINALIZED` của 2 kỳ `11/2026` và `12/2026`, kiểm tra bấm `Tải PDF` sinh Pre-signed URL SigV4 thành công. | Duy nhất, không trùng MD5. |
| 4 | [`w4_cw_logs_lambda_vy.png`](./w4_cw_logs_lambda_vy.png) | CloudWatch Logs (`/aws/lambda/attendance-payroll-pdf-generator`) stream ngày `2026/12/27` ghi nhận 4 lượt invoke Lambda xuất PDF thành công (`0` lỗi). | Có `Account ID: 206520655652`, Region `N. Virginia`, timestamp UTC. |
| 5 | [`w4_cw_dashboard_1h_vy.png`](./w4_cw_dashboard_1h_vy.png) | CloudWatch Dashboard `AttendancePayroll-Dashboard` (khung `1h`) cập nhật số liệu Lambda (`4` Invocations) và RDS (`CPUUtilization`, `FreeStorageSpace` `18.39G`). | Có `Account ID: 206520655652`, Region `N. Virginia`. |
| 6 | [`w4_sns_email_11_2026_vy.png`](./w4_sns_email_11_2026_vy.png) | Email thông báo thật từ AWS SNS (`[AttendancePayroll] Phieu luong 11/2026 - NV004`, lúc `22:12` ngày `27/12/2026`) xác nhận xuất PDF lên S3 thành công. | Duy nhất, không trùng MD5. |
| 7 | [`w4_cost_explorer_final_vy.png`](./w4_cost_explorer_final_vy.png) | AWS Cost Explorer (`2026-12-01` – `2026-12-31`) xác nhận tổng chi phí cuối kỳ là **`$11.30 USD`** (an toàn trong hạn mức `$50.00 USD`). | Có `Account ID: 206520655652`, Region Global/Billing. |
| 8 | [`w4_cost_breakdown_vy.png`](./w4_cost_breakdown_vy.png) | Bảng chi tiết chi phí theo từng dịch vụ trên Cost Explorer (`EC2-Instances $3.60`, `VPC $3.33`, `RDS $3.01`, `KMS $0.65`, `CloudWatch $0.40`, `EC2-Other $0.30`). | Có `Account ID: 206520655652`. |


---

## 2. Minh chứng Ngày 1 — Hạ tầng RDS, Alarms & Elastic Beanstalk (Trương Gia Kiệt)

*(Các tệp ảnh dưới đây do Trương Gia Kiệt thực hiện và lưu đồng bộ khi gộp nhánh lên GitHub)*:
- `w4_rds_available_kiet.png`: Amazon RDS `attendance-payroll-db` trạng thái `Available` (`us-east-1b`).
- `w4_cw_alarms_ok_kiet.png`: Danh sách 3 CloudWatch Alarms (`AttendancePayroll-RDS-HighCPU`, `AttendancePayroll-Lambda-Errors`, `AttendancePayroll-EB-HighCPU`) trạng thái `OK`.
- `w4_eb_env_green_kiet.png`: Elastic Beanstalk `attendance-payroll-env` (`Health: Green`, phiên bản `v3`, Events `2026-12-27`).
- `w4_webapp_health_kiet.png`: Phản hồi `HTTP 200 OK` từ endpoint `/health`.
