# Kịch bản Quay Video Demo Hệ thống (Nhịp gọn 3–6 giây/cảnh, Không lồng tiếng) - Tuần 4

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:** Tạ Thùy Phương Vy (`24110069`) & Trương Gia Kiệt (`24110032`)  
**Môi trường:** AWS Academy Learner Lab — Region `us-east-1` (`Account ID: 206520655652`)  
**Tổng thời lượng thực tế (`demo-full.mp4`):** `06:56` (`<= 10:00` theo yêu cầu đề bài, quay 1 mạch liên tục trên `draw.io`, Web App, GitHub, AWS Console và Gmail)

---

## 0. Nguyên tắc quay

1. Mỗi màn hình/bảng/tệp chỉ giữ **`3–6 giây`** (tổng thời gian vừa đủ đọc/quan sát rõ, không kéo dài lê thê).
2. Độ phân giải `1920x1080`, `25 fps`, định dạng `H.264 (.mp4)`.
3. Chỉ xem dữ liệu, chuyển tab và bấm `Tải PDF` — không tạo/sửa/xóa dữ liệu thật trên Web App và không chạy lệnh dọn/xóa tài nguyên khi đang quay.

---

## 1. Phân đoạn 1 (`00:00 – 00:35`): Kiến trúc, Mạng VPC & Cơ sở dữ liệu

- **`00:00 – 00:12` — Sơ đồ Kiến trúc AWS (`So_Do_Kien_Truc_AWS.png`):** Hiện tiêu đề đề tài, MSSV `24110069` & `24110032`, luồng Elastic Beanstalk -> RDS -> Lambda -> S3 (`SSE-KMS`) -> SNS -> CloudWatch (dừng `5s`).
- **`00:12 – 00:24` — Sơ đồ Mạng VPC (`So_Do_Mang_VPC.png`):** Cuộn qua sơ đồ VPC `10.0.0.0/16` (`2 Public + 2 Private Subnets`, `2 AZ`), `LabRole`/`LabInstanceProfile`, Tags `Project`/`Owner` (dừng `5s`).
- **`00:24 – 00:35` — Sơ đồ CSDL (`So_Do_ERD_CSDL.png`):** Cuộn qua `7` bảng PostgreSQL và vị trí 2 cột mã hóa KMS trong bảng `employees` (dừng `5s`).

---

## 2. Phân đoạn 2 (`00:35 – 02:10`): Demo Toàn bộ Chức năng Web App (`EMPLOYEE` & `HR`)

- **`00:35 – 00:50` — Đăng nhập `EMPLOYEE` (`bao.tq@smallbiz.local`):** Gõ email, mật khẩu, bấm `Đăng nhập`.
- **`00:50 – 00:56` — Tab Chấm công (`EMPLOYEE`):** Hiện bảng lịch sử chấm công (`PRESENT`, giờ làm, giờ tăng ca `OT`) (`5s`).
- **`00:56 – 01:02` — Tab Nghỉ phép (`EMPLOYEE`):** Hiện form xin nghỉ phép và đơn trạng thái `APPROVED` (`5s`).
- **`01:02 – 01:08` — Tab Phiếu lương PDF (`EMPLOYEE`):** Hiện danh sách phiếu lương `FINALIZED` và nút `Tải PDF` (`5s`).
- **`01:08 – 01:22` — Đăng xuất & Đăng nhập `HR` (`hr.demo@smallbiz.local`):** Bấm `Đăng xuất`, đăng nhập `HR` để mở 2 tab quản trị.
- **`01:22 – 01:30` — Tab Nhân viên (HR):** Hiện bảng `NV001`–`NV004` cùng 2 cột `MST (KMS)` và `STK (KMS)` đã giải mã (`6s`).
- **`01:30 – 01:42` — Tab Tính lương (HR):** Hiện quy tắc `payroll_rules` (`22` ngày công, OT `1.5`, BHXH/BHYT/BHTN, TNCN 7 bậc) (`5s`), cuộn xuống bảng lịch sử chốt lương `FINALIZED` `11/2026` & `12/2026` (`5s`).
- **`01:42 – 02:10` — Tab Phiếu lương PDF (HR) & Tải PDF:** Bấm `Tải PDF` mở tab/popup Pre-signed URL SigV4 hiển thị tệp PDF từ S3 (`6s`) rồi đóng popup.

---

## 3. Phân đoạn 3 (`02:10 – 02:45`): Mã nguồn IaC & Kịch bản PowerShell (Chỉ hiển thị)

- **`02:10 – 02:25` — `week_3/iac/platform-monitoring-week3.yaml`:** Cuộn qua `Parameters`, `NoEcho: true`, `ResourceSuffix: -iac`, `LabRole` và khối RDS/Lambda/Alarms/Dashboard (`5s` mỗi đoạn chính).
- **`02:25 – 02:45` — 3 Kịch bản PowerShell Tuần 3:** Chuyển tab hiển thị lần lượt `validate-and-deploy-week3.ps1` (`5s`), `manage-session.ps1` (`5s`) và `cleanup-week3.ps1` (`5s`).

---

## 4. Phân đoạn 4 (`02:45 – 04:05`): Kiểm chứng Đầy đủ Trên AWS Console & Email SNS

- **`02:45 – 03:00` — Amazon RDS (`attendance-payroll-db`):** Hiện trạng thái `Available`, `db.t3.micro`, `us-east-1b` (`5s`), cuộn xuống phần `Connectivity & security` thấy tắt Public Access và `RDSSecurityGroup` mở cổng `5432` (`5s`).
- **`03:00 – 03:10` — AWS KMS (`Key 771d837f-...`):** Hiện trang khóa KMS và chính sách `AllowCloudWatchAlarmsUseOfKey` (`5s`).
- **`03:10 – 03:20` — Amazon S3 (`206520655652-attendance-payroll-payslips-us-east-1`):** Hiện `Objects` (`payslips/`), `Properties` (`SSE-KMS`) và `Permissions` (`Block all public access: On`) (`4–5s` mỗi tab).
- **`03:20 – 03:30` — Email thông báo SNS thật:** Hiện ảnh/hộp thư email `[AttendancePayroll] Phieu luong 11/2026 - NV004` gửi tới `24110032@student.hcmute.edu.vn` (`6s`).
- **`03:30 – 03:42` — CloudWatch Logs:** Hiện stream mới của `/aws/lambda/attendance-payroll-pdf-generator` (`5s`) và `/aws/elasticbeanstalk/attendance-payroll-env` (`4s`).
- **`03:42 – 03:52` — CloudWatch 3 Alarms:** Hiện `AttendancePayroll-Lambda-Errors`, `AttendancePayroll-EB-HighCPU`, `AttendancePayroll-RDS-HighCPU` đều `OK` (`5s`).
- **`03:52 – 04:05` — CloudWatch Dashboard (`AttendancePayroll-Dashboard`):** Hiện 3 biểu đồ Lambda, RDS và Elastic Beanstalk/EC2 (`6s`).

---

## 5. Phân đoạn 5 (`04:05 – 04:20`): Thống kê Chi phí trên AWS Cost Explorer

- **`04:05 – 04:20` — AWS Cost Explorer:** Hiện màn hình `Cost Explorer` trên tài khoản `206520655652` xác nhận tổng chi phí nằm gọn trong hạn mức `50 USD` của Learner Lab (`6s`) và kết thúc video.
