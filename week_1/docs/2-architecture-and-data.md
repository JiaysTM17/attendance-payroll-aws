# Thiết kế Kiến trúc, Mạng VPC và Cơ sở dữ liệu (Tuần 1)

## 1. Kiến trúc tổng quan hệ thống (Phase 1)
Hệ thống được thiết kế theo mô hình phân tầng kết hợp xử lý hướng sự kiện (Event-driven), tách biệt luồng tương tác Web đồng bộ khỏi tác vụ kết xuất tệp PDF bất đồng bộ nhằm giảm tải cho máy chủ ứng dụng.

![Sơ đồ kiến trúc tổng quan AWS](../diagrams/So_Do_Kien_Truc_AWS.png)
*Tệp gốc Draw.io:* [`So_Do_Kien_Truc_AWS.drawio`](../diagrams/So_Do_Kien_Truc_AWS.drawio)

### Các luồng xử lý nghiệp vụ chính
1. **Luồng xác thực và phân quyền (RBAC):**
   - Người dùng (**HR** hoặc **Nhân viên**) truy cập ứng dụng Web triển khai trên **AWS Elastic Beanstalk** thông qua giao thức HTTPS.
   - Backend đối chiếu thông tin tài khoản và vai trò (`HR` / `EMPLOYEE`) lưu trong **Amazon RDS (PostgreSQL)** để cấp quyền tương ứng: HR quản lý nhân sự, duyệt nghỉ phép, cấu hình quy tắc lương và chốt bảng lương; Nhân viên chấm công, gửi đơn nghỉ phép và xem phiếu lương cá nhân.
2. **Luồng chấm công và quản lý nghỉ phép:**
   - Nhân viên thực hiện check-in/check-out hàng ngày hoặc gửi đơn xin nghỉ phép (`ANNUAL`, `SICK`, `UNPAID`, `OTHER`) trên giao diện Web.
   - Dữ liệu được ghi trực tiếp vào các bảng `attendance_records` và `leave_requests` trong Amazon RDS với ràng buộc toàn vẹn dữ liệu.
3. **Luồng tính lương theo quy tắc cấu hình:**
   - Cuối kỳ lương, HR chọn tháng/năm và bộ quy tắc áp dụng từ bảng `payroll_rules` (số ngày công chuẩn, hệ số tăng ca, tỷ lệ đóng bảo hiểm, mức giảm trừ gia cảnh và biểu thuế TNCN lũy tiến 7 bậc).
   - Hệ thống tổng hợp số ngày công, giờ tăng ca từ `attendance_records`, tính toán lương Gross, các khoản bảo hiểm, thuế TNCN và lương Net rồi lưu vào `payroll_runs` và `payslips`.
4. **Luồng xuất phiếu lương PDF và gửi thông báo:**
   - Sau khi HR xác nhận chốt bảng lương (`FINALIZED`), Backend gọi **AWS Lambda** (chạy ngoài VPC dưới quyền `LabRole` để gọi trực tiếp S3 và SNS mà không phát sinh phí NAT Gateway).
   - Lambda kết xuất tệp PDF phiếu lương cho từng nhân viên, lưu vào **Amazon S3** (mã hóa `SSE-KMS`, tắt hoàn toàn quyền truy cập công khai), trả về khóa lưu trữ để cập nhật bảng `payslips`, đồng thời gửi thông báo qua **Amazon SNS**.
   - Khi nhân viên bấm tải phiếu lương, Backend tạo **Pre-signed URL** có thời hạn ngắn để nhân viên tải về an toàn.

---

## 2. Quy hoạch mạng Amazon VPC
Mạng VPC được quy hoạch với dải địa chỉ `10.0.0.0/16` tại region `us-east-1`, trải rộng trên 2 Availability Zones (`us-east-1a` và `us-east-1b`) để đảm bảo tính sẵn sàng cao cho cả tầng Web và DB Subnet Group của RDS.

![Sơ đồ quy hoạch mạng VPC](../diagrams/So_Do_Mang_VPC.png)
*Tệp gốc Draw.io:* [`So_Do_Mang_VPC.drawio`](../diagrams/So_Do_Mang_VPC.drawio)

### Phân chia Subnets, Route Tables và Security Groups
- **Public Subnets (`10.0.1.0/24` và `10.0.2.0/24`):** Gắn với `AttendancePayroll-public-rt` có định tuyến `0.0.0.0/0` qua Internet Gateway (`AttendancePayroll-igw`), bật `MapPublicIpOnLaunch`, dùng để đặt Load Balancer và máy chủ EC2 của Elastic Beanstalk.
- **Private Subnets (`10.0.11.0/24` và `10.0.12.0/24`):** Gắn với `AttendancePayroll-private-rt` chỉ định tuyến nội bộ `10.0.0.0/16`, tắt `MapPublicIpOnLaunch`, tạo thành `DBSubnetGroup` cho Amazon RDS. Nhóm không triển khai NAT Gateway để tiết kiệm ngân sách AWS Learner Lab; ở Tuần 2, việc khởi tạo schema SQL vào RDS sẽ thực hiện gián tiếp qua máy chủ ứng dụng trong Public Subnet.
- **WebApp Security Group (`AttendancePayroll-webapp-sg`):** Mở cổng Inbound TCP `80` (HTTP) và `443` (HTTPS) phục vụ truy cập Web.
- **RDS Security Group (`AttendancePayroll-rds-sg`):** Áp dụng nguyên tắc tối thiểu quyền, chỉ cho phép kết nối Inbound TCP `5432` (PostgreSQL) xuất phát từ `AttendancePayroll-webapp-sg`, chặn hoàn toàn mọi truy cập trực tiếp từ Internet.

---

## 3. Thiết kế Cơ sở dữ liệu (ERD) & Nghiệp vụ tính lương
Cơ sở dữ liệu trên Amazon RDS PostgreSQL gồm 7 bảng chính được chuẩn hóa nhằm đảm bảo tính toàn vẹn giao dịch (ACID) và hỗ trợ cấu hình quy tắc tính lương linh hoạt.

![Sơ đồ thực thể kết hợp ERD](../diagrams/So_Do_ERD_CSDL.png)
*Tệp gốc Draw.io:* [`So_Do_ERD_CSDL.drawio`](../diagrams/So_Do_ERD_CSDL.drawio)

- **Mã nguồn SQL:** [`schema-week1.sql`](../database/schema-week1.sql) (khởi tạo 7 bảng và quy tắc mặc định), [`seed-sample-data.sql`](../database/seed-sample-data.sql) (dữ liệu mô phỏng phòng ban, nhân viên, chấm công, nghỉ phép), [`verify-queries.sql`](../database/verify-queries.sql) (truy vấn kiểm tra).

### Công thức tính lương cấu hình được (theo `payroll_rules`)
1. **Lương Gross:**  
   `Gross = (base_salary / standard_working_days) * working_days + (base_salary / standard_working_days / 8) * overtime_hours * overtime_multiplier`
2. **Bảo hiểm bắt buộc người lao động đóng (10.5%):**  
   `Social_Insurance = base_salary * (si_employee_rate [0.08] + hi_employee_rate [0.015] + ui_employee_rate [0.01])`
3. **Thu nhập tính thuế TNCN:**  
   `Taxable_Income = max(0, Gross - Social_Insurance - personal_deduction [11.000.000] - dependents_count * dependent_deduction [4.400.000])`
4. **Thuế TNCN lũy tiến 7 bậc:** Tính theo cấu hình `tax_brackets_json` (`JSONB` gồm các ngưỡng 5%, 10%, 15%, 20%, 25%, 30%, 35%).
5. **Lương thực nhận (Net):** `Net = Gross - Social_Insurance - Personal_Income_Tax`.

### Bảo mật dữ liệu bảng lương với AWS KMS
- Toàn bộ dung lượng lưu trữ Amazon RDS, các tệp phiếu lương PDF trên Amazon S3 (`SSE-KMS`) và thông điệp trên Amazon SNS đều được mã hóa bằng Customer Managed Key (`alias/AttendancePayroll-kms-key`) có bật `EnableKeyRotation: true`.
- Hai trường thông tin nhạy cảm trong bảng `employees` là `tax_code_encrypted` (mã số thuế) và `bank_account_encrypted` (số tài khoản ngân hàng) được thiết kế để mã hóa bằng AWS KMS ngay ở tầng ứng dụng trước khi ghi xuống cơ sở dữ liệu.
