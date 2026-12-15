# Phân công và Nhật ký công việc - Tuần 2

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
- **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
- **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`Account: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Phân công nhiệm vụ Tuần 2

| Nhóm công việc | Người phụ trách | Nội dung thực hiện | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Amazon RDS PostgreSQL & Backend API** | Trương Gia Kiệt (`24110032`) | Viết script khởi tạo/tạm dừng Amazon RDS (`db.t3.micro`, KMS, Private Subnets); xây dựng Flask Backend API (RBAC, nhân viên + KMS, chấm công, nghỉ phép, tính lương cấu hình theo `payroll_rules`, gọi Lambda & Pre-signed URL); viết bộ kiểm thử `unittest` và `API_CONTRACT.md`. | [`week_2/rds/`](./rds/), [`week_2/webapp/`](./webapp/) |
| **Frontend Web, Elastic Beanstalk & AWS Lambda** | Tạ Thùy Phương Vy (`24110069`) | Xây dựng giao diện Web (HTML/CSS/JS); tạo và deploy môi trường AWS Elastic Beanstalk (`Single instance`, `LabRole`/`LabInstanceProfile`); viết hàm AWS Lambda xuất phiếu lương PDF lưu S3 + gửi SNS (`Confirmed`); tổng hợp `week_2/README.md`. | *(Đang cập nhật khi Vy hoàn thiện)* |

---

## 2. Nhật ký công việc chi tiết (Cập nhật theo ngày)

### 2.1. Trương Gia Kiệt (`24110032`)

| Phiên / Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| Ngày 1 (14/12/2026) | 2.5 giờ | Rà soát nhận xét Tuần 1 của GVHD và toàn bộ yêu cầu Tuần 2; viết kịch bản `create-rds.ps1`, `stop-rds.ps1` cho Amazon RDS PostgreSQL (`db.t3.micro`, KMS Encryption, Private Subnets) và tài liệu `rds/README.md`. | [`rds/create-rds.ps1`](./rds/create-rds.ps1), [`rds/stop-rds.ps1`](./rds/stop-rds.ps1) |
| Ngày 2 (15/12/2026) | 4.5 giờ | Xây dựng lớp kết nối CSDL (`services/db.py`) tự động khởi tạo 7 bảng + dữ liệu mẫu khi chạy trên RDS; viết dịch vụ mã hóa KMS (`kms_service.py`), logic tính thuế TNCN 7 bậc & lương (`payroll_service.py`), tích hợp Lambda/S3 (`aws_integrations.py`), toàn bộ Flask REST API (`app.py`), `API_CONTRACT.md` và chạy pass 5/5 test case trong `test_backend.py`. | [`webapp/app.py`](./webapp/app.py), [`webapp/tests/test_backend.py`](./webapp/tests/test_backend.py) |
| Ngày 3 (15/12/2026) | 1.5 giờ | Chạy `create-rds.ps1` khởi tạo thật Amazon RDS PostgreSQL `attendance-payroll-db` trên AWS Learner Lab (`206520655652`, Endpoint `attendance-payroll-db.ciktmgz5afwt.us-east-1.rds.amazonaws.com:5432`), chụp 4 ảnh minh chứng trên AWS Console (`us-east-1`) lưu vào `week_2/evidence/` và chạy `stop-rds.ps1` tạm dừng DB sau phiên làm việc để tiết kiệm chi phí. | [`week_2/evidence/`](./evidence/README.md) |
| **Tổng cộng (Kiệt)** | **8.5 giờ** | Đạt định mức tối thiểu `>= 8 giờ/tuần` (sẽ bổ sung phiên kiểm thử end-to-end khi ghép Frontend/EB & Lambda của Vy). | - |

### 2.2. Tạ Thùy Phương Vy (`24110069`)

| Phiên / Ngày | Thời lượng | Đầu việc đã thực hiện | Kết quả / Minh chứng |
| :--- | :---: | :--- | :--- |
| Ngày 1 (14/12/2026) | 2.0 giờ | Rà soát nhận xét Tuần 1 của GVHD và toàn bộ yêu cầu Tuần 2; thống nhất giao ước `API_CONTRACT.md`, cấu trúc thư mục `week_2/webapp/`, `week_2/lambda/` và định dạng JSON payload gửi sang Lambda. | [`webapp/API_CONTRACT.md`](./webapp/API_CONTRACT.md) |
| Ngày 2 (14/12/2026) | 2.5 giờ | Xây dựng giao diện Web (`templates/index.html`, `static/css/style.css`, `static/js/app.js`) với Bootstrap 5 hỗ trợ RBAC (`HR`/`EMPLOYEE`), chấm công, nghỉ phép, quản lý nhân viên (KMS), cấu hình quy tắc lương, chốt lương và tải phiếu lương PDF. | [`webapp/templates/index.html`](./webapp/templates/index.html), [`webapp/static/js/app.js`](./webapp/static/js/app.js) |
| Ngày 3 (15/12/2026) | 2.5 giờ | Lập trình hàm AWS Lambda (`lambda_function.py`) dùng `fpdf` kết xuất phiếu lương PDF, lưu lên S3 (SSE-KMS) và gửi thông báo qua SNS; viết kịch bản đóng gói `build_package.ps1`, payload mẫu `test_event.json` và unit test `test_lambda.py`. | [`lambda/lambda_function.py`](./lambda/lambda_function.py), [`lambda/test_lambda.py`](./lambda/test_lambda.py) |
| Ngày 4 (15/12/2026) | 1.5 giờ | Bổ sung cấu hình Elastic Beanstalk (`Procfile`, `.ebextensions/01_python.config`, `week_2/eb/README.md`, `eb-env-vars.example.json`), kiểm thử ghép Frontend với Flask `app.py`, tổng hợp báo cáo `week_2/README.md` và cập nhật `worklog-week-2.md`. | [`eb/README.md`](./eb/README.md), [`week_2/README.md`](./README.md) |
| **Tổng cộng (Vy)** | **8.5 giờ** | Đạt định mức tối thiểu `>= 8 giờ/tuần` (sẽ bổ sung phiên deploy trực tiếp lên Elastic Beanstalk, Lambda Console, xác nhận SNS email và chụp ảnh kiểm thử end-to-end). | - |
