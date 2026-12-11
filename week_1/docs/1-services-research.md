# Nghiên cứu Dịch vụ AWS và Ràng buộc Learner Lab (Tuần 1)

## 1. Dịch vụ vận hành Web Application: Elastic Beanstalk vs Amazon ECS

| Tiêu chí so sánh | AWS Elastic Beanstalk (Lựa chọn cho Phase 1) | Amazon ECS |
| :--- | :--- | :--- |
| **Mô hình vận hành** | PaaS: tự động cấp phát EC2, Load Balancer, Auto Scaling và môi trường runtime (Python/Node.js). | Điều phối container Docker: cần quản lý thêm Amazon ECR, Task Definition, Service và cấu hình mạng chi tiết. |
| **Tích hợp IAM Learner Lab** | Hỗ trợ gắn trực tiếp `LabInstanceProfile` và `LabRole` có sẵn. | Cần cấu hình `TaskExecutionRole` và `TaskRole` trỏ về `LabRole`. |
| **Phù hợp tiến độ 4 tuần** | Triển khai nhanh, tập trung vào nghiệp vụ chấm công, tính lương và tích hợp Lambda/RDS/S3/KMS. | Phù hợp khi hệ thống tách thành nhiều microservices độc lập ở quy mô lớn hơn. |

Nhóm lựa chọn **AWS Elastic Beanstalk** với EC2 `t3.small` (hoặc `t3.micro`) chạy trên Public Subnets để đảm bảo tiến độ 4 tuần và tuân thủ giới hạn instance của AWS Learner Lab.

---

## 2. Phân tích chi tiết các dịch vụ AWS còn lại

### 2.1. Amazon RDS (PostgreSQL)
- **Vai trò:** Cơ sở dữ liệu quan hệ quản lý toàn phần, lưu trữ 7 bảng nghiệp vụ (nhân viên, phòng ban, chấm công, nghỉ phép, quy tắc tính lương, đợt chạy lương, phiếu lương).
- **Lý do chọn PostgreSQL:** Tuân thủ chặt chẽ tính toàn vẹn giao dịch (ACID) cho nghiệp vụ tài chính - tiền lương và hỗ trợ kiểu `JSONB` để lưu biểu thuế TNCN lũy tiến 7 bậc cấu hình linh hoạt.
- **Thông số áp dụng:** Instance `db.t3.micro`, ổ đĩa EBS `gp3` 20 GB (nằm trong mức tối đa 100 GB), đặt trong Private Subnets (`DBSubnetGroup` trên 2 AZs), bật mã hóa `Encryption at rest` bằng AWS KMS, chỉ mở cổng `5432` từ `WebAppSecurityGroup`.

### 2.2. AWS Lambda
- **Vai trò:** Xử lý phi máy chủ theo sự kiện (Serverless), nhận dữ liệu bảng lương từ Web App khi HR chốt lương, kết xuất tệp phiếu lương định dạng PDF, đẩy lên Amazon S3 và phát thông báo qua Amazon SNS.
- **Quyết định kiến trúc mạng:** Chạy ở chế độ mặc định (ngoài VPC) dưới quyền thực thi của `LabRole`. Cách này cho phép Lambda gọi trực tiếp tới S3 và SNS qua mạng AWS mà không cần thuê NAT Gateway (~32 USD/tháng) trong VPC.

### 2.3. Amazon S3
- **Vai trò:** Lưu trữ tập trung toàn bộ tệp phiếu lương PDF được sinh ra.
- **Cấu hình bảo mật 3 lớp:** Bật `Block All Public Access` để ngăn truy cập công khai; bật mã hóa mặc định `SSE-KMS` trỏ tới Customer Managed Key của dự án; bật `Versioning: Enabled` để tránh ghi đè nhầm dữ liệu. Nhân viên tải phiếu lương thông qua `Pre-signed URL` có thời hạn ngắn do Backend cấp phát.

### 2.4. Amazon SNS
- **Vai trò:** Dịch vụ gửi thông báo theo mô hình Publish/Subscribe.
- **Cấu hình áp dụng:** Tạo Topic `AttendancePayroll-notifications` (bật mã hóa KMS) để gửi email thông báo khi có phiếu lương tháng mới hoặc khi trạng thái đơn xin nghỉ phép thay đổi.

### 2.5. AWS KMS
- **Vai trò:** Quản lý khóa mã hóa trung tâm, phục vụ trực tiếp định hướng bảo mật dữ liệu bảng lương của đề tài.
- **Cấu hình áp dụng:** Khởi tạo Customer Managed Key (`alias/AttendancePayroll-kms-key`) bật `EnableKeyRotation: true`. Trong `KeyPolicy`, ngoài quyền quản trị gốc của tài khoản, nhóm bổ sung statement `AllowSNSServiceUseOfKey` cho `sns.amazonaws.com` (`kms:GenerateDataKey*`, `kms:Decrypt`) để SNS Topic hoạt động trơn tru với mã hóa KMS.

### 2.6. Amazon VPC, AWS IAM và Amazon CloudWatch
- **Amazon VPC (`10.0.0.0/16`):** Phân tách tầng Web (`Public Subnets`: `10.0.1.0/24`, `10.0.2.0/24` gắn Internet Gateway) và tầng dữ liệu (`Private Subnets`: `10.0.11.0/24`, `10.0.12.0/24` chỉ định tuyến nội bộ).
- **AWS IAM:** Tuyệt đối không tạo IAM User/Role mới; sử dụng sẵn `LabRole` và `LabInstanceProfile`.
- **Amazon CloudWatch:** Thu thập Logs từ Elastic Beanstalk và AWS Lambda, theo dõi Metrics (CPU, số lỗi thực thi) và thiết lập Alarms ở Tuần 3.

---

## 3. Bảng đối chiếu tuân thủ ràng buộc AWS Learner Lab

| Quy định đề tài / Learner Lab | Cấu hình áp dụng của nhóm | Trạng thái |
| :--- | :--- | :---: |
| Chỉ dùng region `us-east-1` hoặc `us-west-2` | Cố định triển khai tại `us-east-1` (N. Virginia). | Tuân thủ |
| Dùng `LabRole` / `LabInstanceProfile`, không tạo IAM mới | Mẫu CloudFormation không khai báo `AWS::IAM::User` hay `AWS::IAM::Role`. | Tuân thủ |
| EC2 `nano` đến `large`, tối đa 9 instances và 32 vCPU/region | Dự kiến `t3.small` (WebApp) và `db.t3.micro` (RDS). | Tuân thủ |
| EBS tối đa 100 GB (`gp2`/`gp3`) | RDS dùng EBS `gp3` 20 GB; EC2 dùng mặc định <= 30 GB. | Tuân thủ |
| Tag `Project` và `Owner` cho tài nguyên | Gắn đồng bộ `Project=AttendancePayroll` và `Owner=24110069_24110032`. | Tuân thủ |
| Dọn dẹp tài nguyên sau mỗi phiên & báo cáo chi phí | Chuẩn bị sẵn kịch bản [`cleanup-foundation.ps1`](../iac/cleanup-foundation.ps1). | Tuân thủ |
