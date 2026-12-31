# Báo cáo Kiểm thử Tổng thể và Thống kê Chi phí Cuối kỳ - Tuần 4

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:** Tạ Thùy Phương Vy (`24110069`) — Trương Gia Kiệt (`24110032`)  
**Môi trường triển khai:** AWS Academy Learner Lab — Region `us-east-1` (`Account ID: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Kết quả kiểm thử tổng thể hệ thống & Unit Test (Ngày 1)

### 1.1. Khởi động hạ tầng và kiểm tra trạng thái dịch vụ AWS
Trước khi thực hiện kiểm thử tổng thể, nhóm tiến hành khởi động lại cơ sở dữ liệu Amazon RDS và rà soát toàn bộ dịch vụ liên quan trên AWS Console (`Account ID: 206520655652`, Region `us-east-1`):

- **Amazon RDS (`attendance-payroll-db`):** Chuyển trạng thái từ `Stopped temporarily` sang **`Available`** (`db.t3.micro`, PostgreSQL, `us-east-1b`).
- **CloudWatch Alarms (`3/3`):** Cả 3 cảnh báo đều giữ trạng thái **`OK`**:
  - `AttendancePayroll-RDS-HighCPU` (`OK`)
  - `AttendancePayroll-Lambda-Errors` (`OK`)
  - `AttendancePayroll-EB-HighCPU` (`OK`)
- **Elastic Beanstalk (`attendance-payroll-env`, ID: `e-gmi5titdy7`):** Khi phiên Learner Lab vừa bật lại, EC2 `i-03d5a86168dc794a8` khởi động trước thời điểm RDS `Available` khiến `eb-cfn-init` báo lỗi ở lần boot đầu (`net::ERR_CONNECTION_REFUSED` trên cổng 80). Sau khi RDS đạt `Available`, nhóm thực hiện reboot EC2 `i-03d5a86168dc794a8` để `eb-cfn-init` chạy lại đầy đủ (`Completed EB Bootstrapping Script`), đưa môi trường `attendance-payroll-env` (phiên bản `v3`, Python 3.12 trên Amazon Linux 2023) về trạng thái **`Health: Green`** và phản hồi **`HTTP 200 OK`** tại `http://attendance-payroll-env.eba-2rcvnnje.us-east-1.elasticbeanstalk.com/`.

### 1.2. Kết quả chạy lại bộ Unit Test (`6/6 + 2/2`)
Chạy kiểm thử đơn vị cục bộ trên mã nguồn Tuần 2 bằng `python -m unittest`:

| Bộ kiểm thử | Tệp nguồn | Số test | Kết quả | Thời gian chạy | Nội dung kiểm chứng |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Backend Web App** | `week_2/webapp/tests/test_backend.py` | 6 | **6/6 OK** | `0.882s` | `/health`, tính thuế TNCN 7 bậc, phân quyền RBAC (`403`), luồng chấm công & nghỉ phép, HR thêm nhân viên & chốt lương, cập nhật nhân viên & danh sách kỳ lương. |
| **AWS Lambda PDF** | `week_2/lambda/test_lambda.py` | 2 | **2/2 OK** | `0.015s` | Tạo file PDF hợp lệ (`%PDF-1.3`), upload S3 (`SSE-KMS`) và publish thông báo SNS. |

### 1.3. Kết quả kiểm thử liên hoàn API / RDS / KMS / S3 trên môi trường AWS thật
Thực hiện kiểm thử trực tiếp các API trên URL Elastic Beanstalk `http://attendance-payroll-env.eba-2rcvnnje.us-east-1.elasticbeanstalk.com/`:

| STT | Hạng mục kiểm thử | Endpoint / Thành phần | Kết quả thực tế |
| :---: | :--- | :--- | :--- |
| 1 | Kiểm tra tình trạng dịch vụ Web App | `GET /health` | `200 OK` — `{"service":"attendance-payroll-webapp","status":"ok"}` |
| 2 | Đăng nhập tài khoản HR | `POST /api/auth/login` (`hr.demo@smallbiz.local`) | `200 OK` — Vai trò `HR` |
| 3 | Lấy danh sách nhân viên & giải mã KMS | `GET /api/employees` | `200 OK` — Trả về `3` nhân viên (`NV001`, `NV002`, `NV003`) kèm số tài khoản đã giải mã từ bản mã KMS trong RDS (`19035678901234`, `19035678905678`, `19039998887771`). |
| 4 | Đọc cấu hình quy tắc tính lương | `GET /api/payroll/rules` | `200 OK` — Trả về `1` bộ quy tắc hiện hành. |
| 5 | Kiểm tra danh sách kỳ lương | `GET /api/payroll/runs` | `200 OK` — Trả về `1` kỳ lương trạng thái `FINALIZED`. |
| 6 | Lấy danh sách phiếu lương | `GET /api/payslips` | `200 OK` — Trả về `2` phiếu lương đã phát hành. |
| 7 | Sinh liên kết tải PDF chuẩn SigV4 | `GET /api/payslips/2/download` | `200 OK` — URL chứa chữ ký `X-Amz-Algorithm=AWS4-HMAC-SHA256`. |
| 8 | Tải trực tiếp phiếu lương PDF từ S3 | HTTP `GET` vào Pre-signed URL | `200 OK` — Header tệp hợp lệ `b'%PDF-1.3'`. |
| 9 | Đăng nhập tài khoản Nhân viên | `POST /api/auth/login` (`bao.tq@smallbiz.local`) | `200 OK` — Vai trò `EMPLOYEE` |
| 10 | Kiểm tra chặn phân quyền RBAC | `GET /api/employees` (bằng phiên `EMPLOYEE`) | `403 Forbidden` — `{"error":"Chi bo phan HR moi co quyen thuc hien"}` |
| 11 | Xem dữ liệu chấm công cá nhân | `GET /api/attendance` | `200 OK` — Trả về `3` bản ghi chấm công. |
| 12 | Xem danh sách đơn nghỉ phép | `GET /api/leaves` | `200 OK` — Trả về `1` đơn nghỉ phép. |
| 13 | Tạo nhân viên mới mã hóa KMS (`NV004`) | `POST /api/employees` (`tuan.pm@smallbiz.local`) | `201 Created` (`employee_id: 4`) — Mã số thuế `8123456789` và STK được mã hóa bằng AWS KMS trước khi lưu RDS. |
| 14 | Cập nhật nhân viên & mã hóa lại KMS | `PUT /api/employees/4` (`base_salary: 19500000`) | `200 OK` — Kiểm tra lại `GET /api/employees` giải mã chính xác `19500000.0`, MST `8123456789`, STK `19038887776669`. |
| 15 | Chấm công Check-in & Check-out tính OT | `POST /api/attendance/checkin`, `/checkout` (`NV004`) | `201 Created` (`2026-12-27`) -> `200 OK` (`worked_hours: 9.5`, `overtime_hours: 1.5`). |
| 16 | Gửi đơn nghỉ phép & HR duyệt đơn | `POST /api/leaves` -> `PUT /api/leaves/2/decision` | `201 Created` (`leave_id: 2`, `PENDING`) -> `200 OK` (`APPROVED`). |
| 17 | Tính lương & Chốt kỳ lương `11/2026` | `POST /api/payroll/run` -> `POST /api/payroll/2/finalize` | `201 Created` (`run_id: 2`, `4` payslips) -> `200 OK` (`FINALIZED`), kích hoạt Lambda xuất `4` PDF lên S3 (`payslips/2026-11/NV001..004.pdf`), gửi SNS và tải PDF Pre-signed URL `200 OK` (`b'%PDF-1.3'`). |

### 1.4. Minh chứng Ngày 1 (Kiệt)
- `week_4/evidence/w4_rds_available_kiet.png`: Trạng thái Amazon RDS `attendance-payroll-db` đạt `Available` (`Account ID: 206520655652`, Region `us-east-1b`).
- `week_4/evidence/w4_cw_alarms_ok_kiet.png`: Danh sách 3 CloudWatch Alarms ở trạng thái `OK`.
- `week_4/evidence/w4_eb_env_green_kiet.png`: Trạng thái Elastic Beanstalk `attendance-payroll-env` (`Health: Green`, phiên bản `v3`).
- `week_4/evidence/w4_webapp_health_kiet.png`: Phản hồi `HTTP 200 OK` từ endpoint `/health` trên Elastic Beanstalk.

---

## 2. Thống kê và Giải pháp tối ưu chi phí cuối kỳ (Ngày 3 — Tạ Thùy Phương Vy)

### 2.1. Thống kê chi phí trên AWS Cost Explorer (`2026-12-01` – `2026-12-31`)
Sau khi hoàn tất quay Video Demo (`demo-full.mp4`), nhóm kiểm tra **Billing and Cost Management / Cost Explorer** trên tài khoản `206520655652` (Net unblended costs, loại trừ Credit/Refund):

- **Tổng chi phí thực tế tháng 12/2026:** **`$11.30 USD`** (dự báo cuối tháng `$11.94 USD`), hoàn toàn an toàn trong hạn mức **`$50.00 USD`** của AWS Academy Learner Lab.
- **Chi tiết chi phí theo từng dịch vụ:**

| STT | Dịch vụ AWS | Chi phí thực tế (USD) | Ghi chú |
| :-: | :--- | :---: | :--- |
| 1 | `EC2-Instances` (`t3.micro` Elastic Beanstalk) | `$3.60` | Chạy `Single instance`, không dùng ALB/Auto Scaling |
| 2 | `VPC` (Public IPv4 / Elastic IP & lưu lượng) | `$3.33` | Không dùng NAT Gateway |
| 3 | `Relational Database Service` (`db.t3.micro` PostgreSQL) | `$3.01` | Dừng `Stop temporarily` cuối mỗi phiên làm việc |
| 4 | `Key Management Service` (KMS) | `$0.65` | 1 Customer Managed Key (`771d837f-...`) |
| 5 | `CloudWatch` (Logs, 3 Alarms, Dashboard) | `$0.40` | Đặt Log Retention `7 ngày` |
| 6 | `EC2-Other` (EBS `gp3`) | `$0.30` | Dung lượng trong giới hạn `<= 100 GB` |
| 7 | `S3`, `Lambda`, `SNS`, `CloudFormation`, `CloudShell`, `SQS` | `$0.00` | Nằm trong Free Tier / mức sử dụng thấp |
| **Tổng cộng** | **13 dịch vụ** | **`$11.30 USD`** | **Đạt yêu cầu `<= $50.00 USD`** |

### 2.2. Các giải pháp tối ưu chi phí đã áp dụng suốt 4 tuần
1. **Dừng Amazon RDS cuối mỗi phiên (`manage-session.ps1 -Action stop` & `cleanup-final.ps1`):** Giảm tối đa giờ tính phí `db.t3.micro` khi không thao tác.
2. **Kiến trúc `Single instance` trên Elastic Beanstalk:** Không tạo Application Load Balancer hay NAT Gateway, tránh phát sinh cước nền theo giờ.
3. **Đặt Log Retention `7 days` cho CloudWatch Logs:** Tránh tích lũy dung lượng log lâu dài trên `/aws/elasticbeanstalk/attendance-payroll-env`.
4. **Xóa sạch CloudFormation stack test ngay sau khi kiểm chứng (`cleanup-week3.ps1`):** Đảm bảo không chạy song song tài nguyên dư thừa trong suốt Tuần 3–4.
5. **Minh chứng Cost Explorer & Dọn dẹp cuối kỳ:**
   - `week_4/evidence/w4_cost_explorer_final_vy.png`: Tổng quan Cost Explorer (`$11.30 USD`).
   - `week_4/evidence/w4_cost_breakdown_vy.png`: Chi tiết chi phí theo từng dịch vụ.
   - `week_4/evidence/w4_cfn_no_test_stack_kiet.png`: Xác nhận không còn stack test `attendance-payroll-week3-iac`.
   - `week_4/evidence/w4_rds_stopped_final_kiet.png`: Xác nhận RDS `attendance-payroll-db` đã thực hiện `Stop temporarily`.
   - `week_4/evidence/w4_ec2_final_state_kiet.png`: Trạng thái EC2 `i-0c58a363eac13fc30` (`t3.micro`).
