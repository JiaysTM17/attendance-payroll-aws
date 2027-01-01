# Báo cáo Tuần 4 - Kiểm thử tổng thể, Tối ưu chi phí, Video Demo & Tổng kết Phase 1

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:**
- **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
- **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`Account ID: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`  
**Video Demo Hệ thống (`06:56 <= 10:00`, `1920x1080`):** [`demo-full.mp4`](./demo-full.mp4) *(kèm kịch bản [`docs/demo-script.md`](./docs/demo-script.md))*

---

## 1. Tổng hợp hạng mục đã hoàn thành trong Tuần 4

| Hạng mục | Người phụ trách | Nội dung thực hiện | Tài liệu / Minh chứng |
| :--- | :--- | :--- | :--- |
| **Kiểm thử tổng thể & Unit Test** | Trương Gia Kiệt (`24110032`) | Start RDS `attendance-payroll-db` (`Available`), kiểm tra 3 CloudWatch Alarms (`OK`), đưa Elastic Beanstalk (`v3`) về `Health: Green`; chạy lại `test_backend.py` (`6/6`) + `test_lambda.py` (`2/2`); kiểm thử liên hoàn 17 bước (đọc + ghi `POST/PUT` `NV004` KMS, OT `1.5`, nghỉ phép `APPROVED`, chốt lương `11/2026` xuất 4 PDF S3 `SSE-KMS`, email SNS thật, Pre-signed URL SigV4, RBAC `403`). | [`docs/overall-testing-and-cost-report.md`](./docs/overall-testing-and-cost-report.md), [`51b3495`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/51b3495) |
| **Kiểm thử giao diện Web & CloudWatch** | Tạ Thùy Phương Vy (`24110069`) | Kiểm thử E2E giao diện Web (`EMPLOYEE` & `HR`), xác nhận KMS decrypt `NV001–NV004`, kiểm tra CloudWatch Logs (Lambda + EB), `AttendancePayroll-Dashboard` và email SNS thật `[AttendancePayroll] Phieu luong 11/2026 - NV004`. | [`evidence/README.md`](./evidence/README.md), [`evidence/w4_sns_email_11_2026_vy.png`](./evidence/w4_sns_email_11_2026_vy.png) |
| **Video Demo & Chuẩn bị Vấn đáp** | Tạ Thùy Phương Vy & Trương Gia Kiệt | Soạn `demo-script.md`, quay hoàn chỉnh Video Demo `06:56` (`<= 10:00`) qua đủ 5 phân đoạn; soạn tài liệu vấn đáp kỹ thuật 10 câu hỏi trọng tâm (`oral-exam-qa.md`). | [`docs/demo-script.md`](./docs/demo-script.md), [`docs/oral-exam-qa.md`](./docs/oral-exam-qa.md), [`0af87e8`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/0af87e8) |
| **Thống kê Chi phí & Dọn tài nguyên cuối kỳ** | Tạ Thùy Phương Vy & Trương Gia Kiệt | Chụp Cost Explorer cuối kỳ đạt **`$11.30 USD`** (`<= $50.00 USD`); viết `cleanup-final.ps1` (AST `0` lỗi), xác nhận không còn stack test `attendance-payroll-week3-iac` và thực hiện `Stop temporarily` RDS `attendance-payroll-db` (`Stopping`). | [`docs/overall-testing-and-cost-report.md`](./docs/overall-testing-and-cost-report.md), [`scripts/cleanup-final.ps1`](./scripts/cleanup-final.ps1), [`evidence/w4_cost_explorer_final_vy.png`](./evidence/w4_cost_explorer_final_vy.png), [`0af87e8`](https://github.com/JiaysTM17/attendance-payroll-aws/commit/0af87e8) |
| **Báo cáo tổng kết Phase 1 & Hướng nghiên cứu** | Tạ Thùy Phương Vy (`24110069`) | Hoàn thiện báo cáo tổng kết 4 tuần, dẫn lại 3 sơ đồ `week_1/diagrams/`, lộ trình mở rộng Phase 2 (KPI & tuyển dụng), Phase 3 (ML dự báo nghỉ việc) và hướng nghiên cứu `payroll data security` đủ 4 ý. | [`docs/final-report-phase1.md`](./docs/final-report-phase1.md) |
| **Bộ ảnh duy nhất & Worklog Tuần 4** | Trương Gia Kiệt & Tạ Thùy Phương Vy | Tổng hợp `15` ảnh minh chứng duy nhất (`0` trùng MD5), quét `0` `__pycache__` / `0` secret; hoàn thiện nhật ký `9.5 giờ/người` (`>= 8.0 giờ`). | [`evidence/README.md`](./evidence/README.md), [`worklog-week-4.md`](./worklog-week-4.md) |

---

## 2. Tóm tắt Chi phí Cuối kỳ (AWS Cost Explorer — Tháng 12/2026)

- **Tổng chi phí thực tế (Net unblended, loại trừ Credit/Refund):** **`$11.30 USD`** (dự báo cuối tháng `$11.94 USD`) — **An toàn trong hạn mức `$50.00 USD`** của AWS Academy Learner Lab.
- **Chi tiết chính:** `EC2-Instances` (`$3.60`), `VPC` (`$3.33`), `RDS` (`$3.01`), `KMS` (`$0.65`), `CloudWatch` (`$0.40`), `EC2-Other` (`$0.30`); `S3`/`Lambda`/`SNS`/`CloudFormation` (`$0.00`).

---

## 3. Khai báo sử dụng AI trong Tuần 4

- **Các mô hình AI đã sử dụng:** `ChatGPT (GPT-6.2 Sol)`, `Claude (Claude Sonnet 5.5)` và `Gemini (Gemini 4 Hydrogen)`.
- **Phạm vi AI hỗ trợ:** Tham khảo kịch bản kiểm thử API tổng thể, cấu trúc tài liệu vấn đáp kỹ thuật (`oral-exam-qa.md`), khung script dọn tài nguyên PowerShell (`cleanup-final.ps1`), khung kịch bản quay Video Demo và cấu trúc báo cáo tổng kết Phase 1 + hướng nghiên cứu `payroll data security`.
- **Phần nhóm tự thực hiện và kiểm chứng:** Nhóm tự chạy lại toàn bộ unit test (`6/6 + 2/2`), trực tiếp kiểm thử 17 bước trên URL Elastic Beanstalk + RDS thật, tự quay kiểm chứng Video Demo trên AWS Console (`Account ID: 206520655652`), tự kiểm tra số liệu Cost Explorer (`$11.30 USD`), thực hiện Stop RDS cuối kỳ, kiểm tra MD5 `15/15` ảnh duy nhất và đối chiếu `git show --stat` từng commit.
