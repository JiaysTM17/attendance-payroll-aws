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
| **Kiểm thử Backend/RDS/KMS, Tài liệu vấn đáp, Cleanup & Rà soát Git/Bảo mật** | Trương Gia Kiệt (`24110032`) | Khởi động RDS, chạy lại unit test (`6/6 + 2/2`), kiểm thử API/RDS/KMS; viết Mục 1 báo cáo kiểm thử; phối hợp demo RDS/KMS/IaC và soạn tài liệu vấn đáp `oral-exam-qa.md`; viết và chạy `cleanup-final.ps1` sau khi quay xong Video Demo; kiểm tra MD5/SHA-256 ảnh duy nhất (`15` ảnh), quét bảo mật và đối chiếu `git show --stat`. | [`docs/overall-testing-and-cost-report.md`](./docs/overall-testing-and-cost-report.md), [`docs/oral-exam-qa.md`](./docs/oral-exam-qa.md), [`scripts/cleanup-final.ps1`](./scripts/cleanup-final.ps1) |
| **Kiểm thử Web/CloudWatch, Video Demo, Cost Explorer & Báo cáo tổng kết** | Tạ Thùy Phương Vy (`24110069`) | Kiểm thử E2E giao diện Web (`EMPLOYEE`/`HR`) và CloudWatch Dashboard; soạn `demo-script.md` và hoàn thiện Video Demo (`06:56 <= 10 phút`); thống kê Cost Explorer cuối kỳ (`$11.30 USD <= $50 USD`); viết `final-report-phase1.md`, `evidence/README.md`, `week_4/README.md`, cập nhật `README.md` gốc và khai báo AI. | `docs/demo-script.md`, `docs/final-report-phase1.md`, `evidence/README.md`, `README.md` |

---

## 2. Nhật ký công việc chi tiết

### 2.1. Trương Gia Kiệt (`24110032`)

| Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| `28/12/2026` | 2.5 giờ | Khởi động lại Amazon RDS `attendance-payroll-db` từ `Stopped temporarily` lên `Available`; kiểm tra 3 CloudWatch Alarms (`AttendancePayroll-RDS-HighCPU`, `AttendancePayroll-Lambda-Errors`, `AttendancePayroll-EB-HighCPU`) đều ở trạng thái `OK`; xử lý lỗi EC2 boot trước RDS, đưa Elastic Beanstalk `attendance-payroll-env` (`v3`) về `Health: Green` (`200 OK /health`); chạy lại unit test (`test_backend.py` `6/6`, `test_lambda.py` `2/2`); kiểm thử liên hoàn 17 bước (đọc + ghi `POST/PUT` tạo/sửa `NV004` mã hóa/giải mã KMS, Check-in/Check-out OT `1.5`, duyệt nghỉ phép `APPROVED`, chốt lương `11/2026` xuất 4 PDF S3 `SSE-KMS`, SNS, tải PDF SigV4 `200 OK`, RBAC `403`); viết Mục 1 của `overall-testing-and-cost-report.md`, lưu 4 ảnh minh chứng duy nhất và đẩy lên nhánh `main` (`51b3495`). | [`docs/overall-testing-and-cost-report.md`](./docs/overall-testing-and-cost-report.md), [`evidence/w4_rds_available_kiet.png`](./evidence/w4_rds_available_kiet.png), [`evidence/w4_cw_alarms_ok_kiet.png`](./evidence/w4_cw_alarms_ok_kiet.png), [`evidence/w4_eb_env_green_kiet.png`](./evidence/w4_eb_env_green_kiet.png), [`evidence/w4_webapp_health_kiet.png`](./evidence/w4_webapp_health_kiet.png) |
| `01/01/2027` | 2.5 giờ | Rà soát mã nguồn `kms_service.py`, `aws_integrations.py`, `lambda_function.py`, `platform-monitoring-week3.yaml` và 3 script PowerShell; phối hợp trình diễn phần RDS/KMS/IaC khi quay Video Demo (`demo-full.mp4`); soạn hoàn chỉnh tài liệu vấn đáp kỹ thuật [`docs/oral-exam-qa.md`](./docs/oral-exam-qa.md) gồm 10 câu hỏi trọng tâm (`LabRole/LabInstanceProfile`, `Single instance`, `KMS ciphertext` vs `SSE-KMS`, `s3v4`, `AllowCloudWatchAlarmsUseOfKey`, `Parameters` vs `!ImportValue`, `ResourceSuffix: -iac`). | [`docs/oral-exam-qa.md`](./docs/oral-exam-qa.md) |
| `01/01/2027` (Chiều) | 2.5 giờ | Viết kịch bản [`scripts/cleanup-final.ps1`](./scripts/cleanup-final.ps1) và kiểm tra cú pháp PowerShell AST đạt `0` lỗi; sau khi Video Demo và Cost Explorer hoàn tất, xác nhận CloudFormation không còn stack test `attendance-payroll-week3-iac`, kiểm tra EC2 `i-0c58a363eac13fc30` (`t3.micro`) và thực hiện dừng Amazon RDS `attendance-payroll-db` (`Stop temporarily` -> `Stopping`) để tránh phát sinh cước phí; lưu 3 ảnh minh chứng duy nhất. | [`scripts/cleanup-final.ps1`](./scripts/cleanup-final.ps1), [`evidence/w4_cfn_no_test_stack_kiet.png`](./evidence/w4_cfn_no_test_stack_kiet.png), [`evidence/w4_rds_stopped_final_kiet.png`](./evidence/w4_rds_stopped_final_kiet.png), [`evidence/w4_ec2_final_state_kiet.png`](./evidence/w4_ec2_final_state_kiet.png) |
| `01/01/2027` (Tối) | 2.0 giờ | Quét toàn bộ thư mục `week_4/evidence/` bằng mã băm MD5 bảo đảm `15/15` ảnh duy nhất (`0` trùng lặp); quét toàn bộ repo bảo đảm `0` tệp rác `__pycache__` và `0` lộ mật khẩu/secret; chạy `git show --stat` và `git log --date=short` đối chiếu toàn bộ commit hash Tuần 4 của Kiệt và Vy trước khi hoàn thiện nhật ký `9.5 giờ`. | [`docs/overall-testing-and-cost-report.md`](./docs/overall-testing-and-cost-report.md) |
| **Tổng cộng (Kiệt)** | **9.5 giờ** | Đạt yêu cầu `>= 8.0 giờ/tuần`. | - |

### 2.2. Tạ Thùy Phương Vy (`24110069`)

| Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| `27/12/2026` | 2.5 giờ | Đăng nhập Web App Elastic Beanstalk (`EMPLOYEE` `bao.tq@smallbiz.local` & `HR` `hr.demo@smallbiz.local`) kiểm thử giao diện chấm công, nghỉ phép `APPROVED`, danh sách `NV001`–`NV004` giải mã `MST (KMS)` & `STK (KMS)`, `payroll_rules`, đợt lương `FINALIZED`, xác nhận email SNS thật `[AttendancePayroll] Phieu luong 11/2026 - NV004` và bấm `Tải PDF` Pre-signed URL SigV4 thành công; kiểm tra CloudWatch Logs & `AttendancePayroll-Dashboard`; lưu 6 ảnh minh chứng duy nhất. | [`evidence/w4_webapp_employee_payslip_vy.png`](./evidence/w4_webapp_employee_payslip_vy.png), [`evidence/w4_webapp_hr_employees_kms_vy.png`](./evidence/w4_webapp_hr_employees_kms_vy.png), [`evidence/w4_webapp_hr_payslips_vy.png`](./evidence/w4_webapp_hr_payslips_vy.png), [`evidence/w4_cw_logs_lambda_vy.png`](./evidence/w4_cw_logs_lambda_vy.png), [`evidence/w4_cw_dashboard_1h_vy.png`](./evidence/w4_cw_dashboard_1h_vy.png), [`evidence/w4_sns_email_11_2026_vy.png`](./evidence/w4_sns_email_11_2026_vy.png) |
| `29/12/2026` | 2.5 giờ | Soạn kịch bản `week_4/docs/demo-script.md` (`5` phân đoạn trực quan); chủ trì quay màn hình hoàn chỉnh Video Demo hệ thống (`demo-full.mp4`, độ phân giải `1920x1080`, thời lượng `06:56 <= 10:00`) qua draw.io, Web App `EMPLOYEE`/`HR` + `Tải PDF`, GitHub IaC/PowerShell, AWS Console, Gmail SNS thật và Cost Explorer; xác nhận hoàn thành Điểm chốt chặn 2 trước khi dọn tài nguyên. | `docs/demo-script.md`, `demo-full.mp4` |
| `31/12/2026` | 2.5 giờ | Kiểm tra AWS Billing and Cost Management / Cost Explorer trên tài khoản `206520655652` (`2026-12-01` – `2026-12-31`), ghi nhận tổng chi phí cuối kỳ là **`$11.30 USD`** (`<= $50.00 USD`) và chi tiết từng dịch vụ; chụp 2 ảnh Cost Explorer duy nhất; bổ sung Mục 2 vào `docs/overall-testing-and-cost-report.md`; viết hoàn chỉnh `docs/final-report-phase1.md` đủ 6 phần (kèm 3 sơ đồ `week_1/diagrams/`, định hướng Phase 2–3 và nghiên cứu `payroll data security` đủ 4 ý). | `docs/final-report-phase1.md`, `w4_cost_explorer_final_vy.png`, `w4_cost_breakdown_vy.png` |
| `31/12/2026` (Phiên 2) | 2.0 giờ | Hoàn thiện `week_4/evidence/README.md` cho toàn bộ 15 ảnh duy nhất (chuẩn `Account ID: 206520655652`), viết hoàn chỉnh `week_4/README.md` (gắn link Video Demo, tóm tắt chi phí `$11.30 USD`, bảng hạng mục và khai báo 3 AI), cập nhật trạng thái Tuần 4 trong `README.md` gốc và hoàn tất `Khai_Bao_Su_Dung_AI_Tuan_4.docx`. | `evidence/README.md`, `README.md` |
| **Tổng cộng (Vy)** | **9.5 giờ** | Đạt yêu cầu `>= 8.0 giờ/tuần`. | - |
