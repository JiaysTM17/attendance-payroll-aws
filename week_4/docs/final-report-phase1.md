# Báo cáo Tổng kết Phase 1, Lộ trình Mở rộng Phase 2–3 & Hướng Nghiên cứu

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Đề tài lớn (Large-scale Special Topic):** Comprehensive HR Management System (HRM)  
**Thành viên nhóm:**
- **Tạ Thùy Phương Vy** — MSSV: `24110069` (Trưởng nhóm)
- **Trương Gia Kiệt** — MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab — Region `us-east-1` (`Account ID: 206520655652`, `LabRole` / `LabInstanceProfile`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

---

## 1. Tổng kết kết quả thực hiện 4 tuần (Phase 1)

Sau 4 tuần triển khai liên tục, nhóm đã hoàn thiện phiên bản **Phase 1** chạy khép kín trên AWS Academy Learner Lab với đầy đủ mã nguồn, hạ tầng tự động (IaC), giám sát và minh chứng thực tế:

- **Tuần 1 (Thiết kế & Hạ tầng nền):** Nghiên cứu dịch vụ AWS, thiết kế kiến trúc hệ thống, 4 luồng nghiệp vụ, thiết kế CSDL 7 bảng và dựng hạ tầng nền qua CloudFormation (`VPC 10.0.0.0/16` gồm `2 Public + 2 Private Subnets`, `Security Groups`, `S3 SSE-KMS`, `AWS KMS`, `Amazon SNS`, `LabRole`/`LabInstanceProfile`), gắn Tags đồng bộ.
- **Tuần 2 (Triển khai chức năng cốt lõi):** Triển khai Amazon RDS PostgreSQL (tự động khởi tạo 7 bảng + dữ liệu mẫu), phát triển Web App Flask + Gunicorn trên Elastic Beanstalk (phân quyền RBAC `HR`/`EMPLOYEE`, chấm công tính OT, nghỉ phép, tính lương TNCN 7 bậc, mã hóa KMS cho MST/STK), AWS Lambda xuất phiếu lương PDF lưu S3 (`SSE-KMS`) và gửi email SNS (`Confirmed`), xử lý chuẩn `SigV4` cho S3 Pre-signed URL.
- **Tuần 3 (Tích hợp, Bảo mật & Giám sát/IaC):** Kiểm thử tích hợp khép kín, rà soát bảo mật (`S3 Block all public access: On`, `RDSSecurityGroup` chỉ mở `5432` cho EB SG, không lộ secret), cấu hình CloudWatch Logs (`Lambda` + `EB Log streaming`), 3 CloudWatch Alarms nối SNS (xử lý `AllowCloudWatchAlarmsUseOfKey` trên KMS Key Policy), `AttendancePayroll-Dashboard` và đóng gói IaC `platform-monitoring-week3.yaml` + 3 script PowerShell.
- **Tuần 4 (Kiểm thử tổng thể, Tối ưu chi phí, Video Demo & Tổng kết):** Chạy lại unit test (`6/6 + 2/2`), kiểm thử liên hoàn 17 bước trên AWS thật (`NV001–NV004`), quay hoàn chỉnh Video Demo (`<= 10 phút`), thống kê chi phí cuối kỳ (`$11.30 USD <= $50.00 USD`), viết script `cleanup-final.ps1`, dừng RDS cuối kỳ và tổng kết báo cáo Phase 1.

---

## 2. Sơ đồ Kiến trúc, Mạng VPC và Cơ sở dữ liệu

Toàn bộ sơ đồ thiết kế chuẩn từ Tuần 1 được giữ nguyên tính nhất quán làm nền tảng triển khai và mở rộng:

- **Sơ đồ Kiến trúc Tổng thể AWS:** [`../../week_1/diagrams/So_Do_Kien_Truc_AWS.png`](../../week_1/diagrams/So_Do_Kien_Truc_AWS.png) — Kết nối Elastic Beanstalk (`Single instance`) -> Amazon RDS PostgreSQL (`Private Subnets`) -> AWS Lambda -> Amazon S3 (`SSE-KMS`) -> Amazon SNS -> CloudWatch.
- **Sơ đồ Mạng VPC (`10.0.0.0/16`):** [`../../week_1/diagrams/So_Do_Mang_VPC.png`](../../week_1/diagrams/So_Do_Mang_VPC.png) — Phân tách `2 Public Subnets` và `2 Private Subnets` trên `2 Availability Zones`, không tạo NAT Gateway để tối ưu chi phí.
- **Sơ đồ Cơ sở dữ liệu ERD (7 bảng):** [`../../week_1/diagrams/So_Do_ERD_CSDL.png`](../../week_1/diagrams/So_Do_ERD_CSDL.png) — Gồm `departments`, `employees`, `attendance_records`, `leave_requests`, `payroll_rules`, `payroll_runs`, `payslips` (chi tiết tại [`../../docs/data-schema.md`](../../docs/data-schema.md)).

---

## 3. Tổng hợp Hạ tầng AWS, Bảo mật và Kết quả Kiểm thử

- **Tuân thủ giới hạn AWS Academy Learner Lab:** Chỉ sử dụng Region `us-east-1`, dùng `LabRole`/`LabInstanceProfile` (không tạo IAM User/Role mới), `1` EC2 `t3.micro` (`<= 9` instances, `<= 32` vCPU), EBS `gp3` (`<= 100 GB`), gắn đầy đủ Tags `Project`/`Owner`.
- **Bảo mật dữ liệu đa lớp:**
  - Tầng ứng dụng (`kms_service.py`): Mã hóa trường nhạy cảm (`tax_code_encrypted`, `bank_account_encrypted`) bằng AWS KMS trước khi lưu RDS (`kms:<base64>`).
  - Tầng lưu trữ: RDS bật `StorageEncrypted`, S3 bật `SSE-KMS` (`771d837f-7111-48a6-9711-552fc9f2c28d`) và `Block all public access: On`.
  - Tầng truyền tải & tải tệp: Pre-signed URL bắt buộc dùng `signature_version="s3v4"` (`ExpiresIn=300` giây), kiểm tra RBAC trước khi sinh URL.
- **Kết quả kiểm thử tổng thể (Tuần 4):**
  - Unit Test cục bộ: `test_backend.py` đạt **`6/6 OK`**, `test_lambda.py` đạt **`2/2 OK`**.
  - Kiểm thử E2E trên Elastic Beanstalk + RDS thật: **17/17** bước đọc + ghi (`POST/PUT` tạo/sửa `NV004` mã hóa/giải mã KMS, Check-in/Check-out OT `1.5`, duyệt nghỉ phép `APPROVED`, chạy & chốt kỳ lương `11/2026` xuất 4 PDF lên S3, nhận email SNS thật `[AttendancePayroll] Phieu luong 11/2026 - NV004`, tải PDF SigV4 `200 OK`, chặn RBAC `403`).

---

## 4. Tổng kết Chi phí Cuối kỳ và Giải pháp Tối ưu

- **Tổng chi phí thực tế tháng 12/2026 (AWS Cost Explorer):** **`$11.30 USD`** (dự báo `$11.94 USD`), đạt chuẩn an toàn rất xa dưới hạn mức **`$50.00 USD`** của Learner Lab.
- **Phân bổ chính:** `EC2-Instances` (`$3.60`), `VPC` (`$3.33`), `RDS` (`$3.01`), `KMS` (`$0.65`), `CloudWatch` (`$0.40`), `EC2-Other` (`$0.30`); các dịch vụ `S3`, `Lambda`, `SNS`, `CloudFormation` ở mức `$0.00`.
- **Chi tiết bảng thống kê và biện pháp tối ưu:** Xem [`overall-testing-and-cost-report.md`](./overall-testing-and-cost-report.md).

---

## 5. Lộ trình Mở rộng sang Hệ thống HRM Toàn diện (Phase 2 & Phase 3)

Toàn bộ phần mở rộng tiếp theo sẽ **tái sử dụng nguyên vẹn hạ tầng IaC (`week_1` + `week_3`) và mã nguồn nền của Phase 1**, đồng thời giữ đúng các giới hạn của AWS Academy Learner Lab (`us-east-1`/`us-west-2`, `LabRole`, `<= 32 vCPU`, `<= 100 GB EBS`, ngân sách `<= $50 USD`):

- **Phase 2 — Đánh giá KPI & Tuyển dụng (KPI Evaluation and Recruitment):**
  - Mở rộng lược đồ CSDL thêm các bảng `kpi_cycles`, `kpi_evaluations`, `job_postings`, `candidates`, `interviews`.
  - Tái sử dụng S3 (`SSE-KMS`) để lưu trữ CV ứng viên và hồ sơ đánh giá KPI qua Pre-signed URL `s3v4`, tận dụng Amazon SNS gửi thông báo lịch phỏng vấn/kết quả duyệt KPI và dùng CloudWatch theo dõi API mới.
- **Phase 3 — Phân tích & Dự báo Nghỉ việc bằng Học máy (ML-based Attrition Analysis):**
  - Thu thập dữ liệu tổng hợp từ lịch sử chấm công (`working_days`, `overtime_hours`), tần suất nghỉ phép (`leave_requests`), biến động lương (`payslips`) và điểm KPI ở Phase 2.
  - Huấn luyện mô hình phân loại nhẹ (Logistic Regression / Random Forest / XGBoost hoặc Amazon SageMaker nếu được cấp quyền trong Lab) để tính điểm rủi ro nghỉ việc theo từng nhân viên và hiển thị cảnh báo sớm trên bảng điều khiển dành riêng cho HR.

---

## 6. Đề xuất Hướng Nghiên cứu: Bảo mật Dữ liệu Bảng lương (`Payroll Data Security`)

### 6.1. Câu hỏi nghiên cứu (Research Question)
> *Trong mô hình hệ thống chấm công và tính lương triển khai trên môi trường đám mây giới hạn tài nguyên (AWS Academy Learner Lab), việc kết hợp mã hóa cấp trường dữ liệu bằng AWS KMS (`Application-level Envelope/Direct Encryption`) cùng lưu trữ phiếu lương `SSE-KMS` và `S3 Pre-signed URL SigV4` giúp giảm thiểu rủi ro rò rỉ dữ liệu nhạy cảm như thế nào so với chỉ mã hóa ở tầng đĩa lưu trữ (`RDS Storage Encryption`), và mức đánh đổi về độ trễ API cũng như chi phí KMS là bao nhiêu?*

### 6.2. Phương pháp thực nghiệm (Experimental Method)
- Thiết lập 2 cấu hình so sánh trên cùng cặp Elastic Beanstalk (`t3.micro`) và Amazon RDS (`db.t3.micro`, `us-east-1`):
  - **Cấu hình A (Baseline):** Chỉ bật mã hóa đĩa lưu trữ mặc định trên RDS (`StorageEncrypted`) và S3 `SSE-S3`, lưu plaintext MST/STK trong bảng `employees`.
  - **Cấu hình B (Đề xuất của nhóm — Multi-layer KMS):** Mã hóa MST/STK bằng `AWS KMS Encrypt/Decrypt` (`kms_service.py`) trước khi lưu RDS, bật `SSE-KMS` trên S3 và bắt buộc `signature_version="s3v4"` cho Pre-signed URL.
- Chạy kịch bản kiểm thử lặp lại ở các mức tải (`10`, `50`, `100` nhân viên) cho các API `POST /api/employees`, `GET /api/employees` và `POST /api/payroll/<id>/finalize`.

### 6.3. Các chỉ số đo lường trên AWS (Measurements on AWS)
- **Độ trễ phản hồi (API Latency p50/p95):** Đo thời gian gọi `GET /api/employees` và `POST /api/payroll/run` qua CloudWatch Logs / thời gian thực thi Lambda (`Report Duration` ms).
- **Mức độ bảo vệ khi lộ quyền truy cập DB:** Kiểm tra trực tiếp dữ liệu trả về từ câu lệnh `SELECT` trên PostgreSQL (Cấu hình A lộ plaintext; Cấu hình B chỉ thấy chuỗi `kms:<base64>` không đọc được nếu thiếu quyền `kms:Decrypt`).
- **Chi phí phát sinh (`AWS Cost Explorer`):** Theo dõi chi phí `KMS API Requests` (`$0.65` trong tháng 12/2026) và tổng chi phí tháng (`$11.30 USD`).

### 6.4. So sánh với các phương pháp thay thế (Comparison with Alternative Approaches)

| Tiêu chí so sánh | Chỉ bật RDS Encryption at Rest | Mã hóa AES tự quản lý khóa trong App | **KMS Direct / Envelope + S3 SSE-KMS (Đề xuất)** |
| :--- | :--- | :--- | :--- |
| **Chống lộ dữ liệu khi bị `SELECT` DB / lộ backup** | Không (DB tự giải mã cho mọi phiên kết nối hợp lệ) | Có (nhưng khóa nằm cùng tầng App/env) | **Có (khóa không bao giờ rời khỏi AWS KMS)** |
| **Kiểm soát truy cập & Audit log** | Mức kết nối DB | Khó theo dõi tập trung | **Tích hợp IAM `LabRole` & CloudTrail/KMS Policy** |
| **Độ trễ API** | Rất thấp (~vài ms) | Thấp (~vài ms) | **Chấp nhận được cho SMB** *(~20–50ms/lần gọi KMS; tối ưu bằng Envelope/Cache khi lên quy mô lớn)* |
| **Phù hợp với Learner Lab** | Cao | Trung bình | **Rất cao** *(chi phí KMS rất nhỏ `$0.65/tháng`, không cần dịch vụ ngoài)* |
