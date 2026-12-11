# Kế hoạch tổng thể 4 tuần và Mục tiêu Tuần 1

## 1. Tổng quan đề tài và phạm vi Phase 1
- **Tên đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps).
- **Mục tiêu 4 tuần (Phase 1):** Xây dựng phiên bản chạy thực tế trên AWS Learner Lab (`us-east-1`) kèm báo cáo, mã nguồn/IaC trên Git và minh chứng đầy đủ. Hệ thống quản lý nhân viên, chấm công, nghỉ phép, tính lương theo quy tắc cấu hình (thuế TNCN, BHXH), xuất phiếu lương PDF qua Lambda + S3 + KMS, gửi thông báo qua SNS và phân quyền RBAC (`HR` / `EMPLOYEE`) với dữ liệu mô phỏng.
- **Định hướng mở rộng dài hạn (Phase 2 - Phase 3 - Research):** Phase 1 là nền tảng để mở rộng thành hệ thống HRM toàn diện (Phase 2: KPI & tuyển dụng; Phase 3: dự báo nghỉ việc bằng ML; Hướng nghiên cứu: bảo mật dữ liệu bảng lương).

## 2. Kế hoạch chi tiết 4 tuần (tối thiểu 8 giờ/sinh viên/tuần)

| Tuần | Trọng tâm công việc | Sản phẩm đầu ra chính |
| :---: | :--- | :--- |
| **Tuần 1** | Nghiên cứu dịch vụ AWS, thiết kế kiến trúc hệ thống, vẽ sơ đồ (Kiến trúc, VPC, ERD), dựng hạ tầng nền (`VPC`, `Subnets`, `Security Groups`, `IAM LabRole`, `S3`, `KMS`, `SNS`) và gắn đầy đủ Tags. | Sơ đồ Draw.io, CloudFormation template, SQL schema, Worklog và ảnh minh chứng AWS Console. |
| **Tuần 2** | Khởi tạo Amazon RDS PostgreSQL (nạp `schema-week1.sql` và dữ liệu mô phỏng), phát triển và deploy Web App lên Elastic Beanstalk, viết hàm AWS Lambda xuất PDF lưu S3 và gửi SNS, kiểm thử từng thành phần. | Web App chạy trên EB, RDS có dữ liệu, Lambda tạo PDF hoạt động và ảnh minh chứng Tuần 2. |
| **Tuần 3** | Tích hợp luồng end-to-end, hoàn thiện bảo mật (mã hóa trường nhạy cảm bằng KMS, Pre-signed URL), thiết lập giám sát Amazon CloudWatch (Logs, Metrics, Alarms) và hoàn thiện IaC. | Hệ thống tích hợp hoàn chỉnh, dashboard/alarms CloudWatch và bộ template IaC. |
| **Tuần 4** | Kiểm thử tổng thể mọi kịch bản HR và Nhân viên, tối ưu chi phí, thu thập đủ minh chứng, dọn dẹp tài nguyên cuối kỳ, báo cáo chi phí, viết báo cáo tổng kết và quay video demo (<= 10 phút). | Báo cáo hoàn chỉnh, bảng thống kê chi phí, video demo và chuẩn bị vấn đáp. |

## 3. Tiêu chí nghiệm thu Tuần 1
- Không tạo mới bất kỳ IAM User hoặc IAM Role nào; xác minh thành công `LabRole` và `LabInstanceProfile`.
- Triển khai thành công Stack CloudFormation tại `us-east-1`, gắn đồng bộ `Project=AttendancePayroll` và `Owner=24110069_24110032` cho mọi tài nguyên.
- Lưu đầy đủ ảnh chụp màn hình AWS Console thực tế vào [`../evidence/`](../evidence/).
