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
| Ngày 4 (17/12/2026) | 1.5 giờ | Phối hợp ghép Backend API với Frontend & Elastic Beanstalk của Vy, xác nhận khởi tạo 7 bảng + dữ liệu mẫu trên RDS thật, phát hiện & sửa lỗi SigV4 (`signature_version="s3v4"`) trong `services/aws_integrations.py` cho S3 Pre-signed URL (`SSE-KMS`), chạy kiểm thử end-to-end trên URL EB (`attendance-payroll-env.eba-2rcvnnje.us-east-1.elasticbeanstalk.com`) và bổ sung 4 ảnh kiểm thử vào `week_2/evidence/`. | [`services/aws_integrations.py`](./webapp/services/aws_integrations.py), [`week_2/evidence/`](./evidence/README.md) |
| **Tổng cộng (Kiệt)** | **10.0 giờ** | Đạt định mức tối thiểu `>= 8 giờ/tuần` và hoàn tất toàn bộ phần việc + kiểm thử ghép hệ thống Tuần 2. | - |

### 2.2. Tạ Thùy Phương Vy (`24110069`)
- *(Chờ Vy cập nhật chi tiết phần Frontend, Elastic Beanstalk, Lambda PDF/S3/SNS và ảnh minh chứng tương ứng).*
