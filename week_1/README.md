# Tuần 1 — Nghiên cứu dịch vụ, thiết kế kiến trúc và khởi tạo hạ tầng nền

**Thời gian thực hiện:** 06/12/2026 – 11/12/2026  
**Thành viên nhóm:**
1. **Tạ Thùy Phương Vy** - MSSV: `24110069` (Trưởng nhóm)
2. **Trương Gia Kiệt** - MSSV: `24110032` (Thành viên)

**Môi trường triển khai:** AWS Academy Learner Lab (`Account ID: 206520655652`)  
**Region:** `us-east-1` (N. Virginia)  
**Tags:** `Project: AttendancePayroll` | `Owner: 24110069_24110032`

---

## 1. Mục tiêu và Tổng hợp sản phẩm Tuần 1
Trong Tuần 1, nhóm đã hoàn tất việc nghiên cứu 9 dịch vụ AWS theo yêu cầu đề tài, thiết kế kiến trúc phân tầng hướng sự kiện, quy hoạch mạng VPC, chuẩn hóa lược đồ CSDL PostgreSQL 7 bảng, đóng gói hạ tầng nền bằng CloudFormation và triển khai chạy thật trên tài khoản AWS Learner Lab.

| Hạng mục | Nội dung chính | Tệp chi tiết |
| :--- | :--- | :--- |
| **Kế hoạch 4 tuần** | Lộ trình Phase 1 và tiêu chí nghiệm thu Tuần 1 | [`docs/0-plan.md`](./docs/0-plan.md) |
| **Nghiên cứu dịch vụ AWS** | So sánh EB vs ECS, phân tích 9 dịch vụ & ràng buộc Learner Lab | [`docs/1-services-research.md`](./docs/1-services-research.md) |
| **Kiến trúc, VPC & ERD** | 4 luồng nghiệp vụ, quy hoạch VPC, công thức lương & bảo mật KMS | [`docs/2-architecture-and-data.md`](./docs/2-architecture-and-data.md) |
| **Sơ đồ Draw.io & PNG** | Sơ đồ Kiến trúc AWS, Mạng VPC và ERD cơ sở dữ liệu | [`So_Do_Kien_Truc_AWS.png`](./diagrams/So_Do_Kien_Truc_AWS.png), [`So_Do_Mang_VPC.png`](./diagrams/So_Do_Mang_VPC.png), [`So_Do_ERD_CSDL.png`](./diagrams/So_Do_ERD_CSDL.png) |
| **Hạ tầng IaC** | CloudFormation template & script deploy/cleanup trên Windows | [`foundation-week1.yaml`](./iac/foundation-week1.yaml), [`setup-foundation.ps1`](./iac/setup-foundation.ps1), [`cleanup-foundation.ps1`](./iac/cleanup-foundation.ps1) |
| **Cơ sở dữ liệu SQL** | Tạo 7 bảng PostgreSQL, dữ liệu mô phỏng và truy vấn kiểm tra | [`schema-week1.sql`](./database/schema-week1.sql), [`seed-sample-data.sql`](./database/seed-sample-data.sql), [`verify-queries.sql`](./database/verify-queries.sql) |
| **Nhật ký công việc** | Phân công và log giờ làm việc (Vy: 10.0 giờ, Kiệt: 9.5 giờ) | [`worklog-week-1.md`](./worklog-week-1.md) |

---

## 2. Tài nguyên đã triển khai thực tế trên AWS Learner Lab
Stack CloudFormation `attendance-payroll-week1-foundation` đã triển khai thành công (`CREATE_COMPLETE` lúc `2026-12-11 08:53:57 UTC+0700`) với đầy đủ Tag `Project=AttendancePayroll` và `Owner=24110069_24110032`:

| Dịch vụ / Tài nguyên | Tên / ID thực tế trên AWS (`us-east-1`) | Trạng thái / Cấu hình chính |
| :--- | :--- | :--- |
| **CloudFormation Stack** | `attendance-payroll-week1-foundation` | `CREATE_COMPLETE` (9 Outputs) |
| **Amazon VPC** | `vpc-05aefcb28925b1e9a` (`AttendancePayroll-vpc`) | CIDR `10.0.0.0/16`, 1 IGW (`igw-03cc4f9f878446b61`) |
| **Public Subnets** | `subnet-0666235711ceacca3` (`10.0.1.0/24`), `subnet-0227c751ddc074cfd` (`10.0.2.0/24`) | `Available`, gắn `AttendancePayroll-public-rt` |
| **Private Subnets** | `subnet-0f70db9ca120011b6` (`10.0.11.0/24`), `subnet-0b4a24fa7bb8349e7` (`10.0.12.0/24`) | `Available`, gắn `AttendancePayroll-private-rt` |
| **Security Groups** | `sg-0192b6f931bea44dd` (`webapp-sg`), `sg-05b3d92371ca46cf8` (`rds-sg`) | WebApp mở 80/443; RDS chỉ mở 5432 từ WebApp SG |
| **RDS DB Subnet Group** | `attendance-payroll-week1-foundation-dbsubnetgroup-ljnde8ii4cr2` | Gom 2 Private Subnets trên 2 AZs |
| **AWS KMS Key** | `arn:aws:kms:us-east-1:206520655652:key/771d837f-7111-48a6-9711-552fc9f2c28d` | `Enabled`, `alias/AttendancePayroll-kms-key` |
| **Amazon S3 Bucket** | `206520655652-attendance-payroll-payslips-us-east-1` | `Versioning: Enabled`, `SSE-KMS`, `Block Public Access` |
| **Amazon SNS Topic** | `arn:aws:sns:us-east-1:206520655652:AttendancePayroll-notifications` | Standard Topic, bật mã hóa KMS, đủ 5 Tags |
| **AWS IAM Role** | `arn:aws:iam::206520655652:role/LabRole` | Dùng sẵn từ Learner Lab (không tạo IAM mới) |

---

## 3. Minh chứng triển khai thực tế (AWS Console Screenshots)
Danh sách ghi chú đầy đủ xem tại [`evidence/README.md`](./evidence/README.md):

| STT | Hạng mục kiểm tra | Tệp ảnh minh chứng |
| :---: | :--- | :--- |
| 1 | CloudFormation Stack `CREATE_COMPLETE` & 9 Outputs | [`cfn_stack_outputs.png`](./evidence/cfn_stack_outputs.png) |
| 2 | 04 Subnets trong VPC `AttendancePayroll-vpc` | [`vpc_subnets.png`](./evidence/vpc_subnets.png) |
| 3 | Security Groups cho WebApp và Amazon RDS | [`ec2_security_groups.png`](./evidence/ec2_security_groups.png) |
| 4 | S3 Bucket bật `Bucket Versioning: Enabled` | [`s3_properties_versioning.png`](./evidence/s3_properties_versioning.png) |
| 5 | S3 Bucket cấu hình mã hóa mặc định `SSE-KMS` | [`s3_properties_encryption_kms.png`](./evidence/s3_properties_encryption_kms.png) |
| 6 | Customer Managed Key trên AWS KMS (`Enabled`) | [`kms_customer_managed_key.png`](./evidence/kms_customer_managed_key.png) |
| 7 | SNS Topic kèm tab `Tags` (`Project`, `Owner`) | [`sns_topic_tags.png`](./evidence/sns_topic_tags.png) |
| 8 | Chi tiết `LabRole` có sẵn trên AWS Learner Lab | [`iam_labrole_detail.png`](./evidence/iam_labrole_detail.png) |
| 9 | Ghi nhận Tag Editor bị giới hạn bởi SCP của Learner Lab | [`tag_editor_scp_note.png`](./evidence/tag_editor_scp_note.png) |

---

## 4. Khai báo sử dụng công cụ AI (AI-Assisted Declaration)
Nhóm tuân thủ quy định khai báo minh bạch phần hỗ trợ của LLM/AI và làm chủ toàn bộ cấu hình, mã nguồn khi bảo vệ vấn đáp:
- **ChatGPT (`GPT-6.2 Sol`):** Tham khảo thiết kế kiến trúc, chia VPC Public/Private Subnets, khung CloudFormation và gợi ý 7 bảng SQL PostgreSQL. Nhóm tự chỉnh lại Lambda chạy ngoài VPC để tránh phí NAT Gateway, bổ sung quyền `sns.amazonaws.com` vào `KeyPolicy` của KMS, sửa đường dẫn tiếng Việt trong script PowerShell, gắn tag `Owner=24110069_24110032` và thêm `UNIQUE` + `ON CONFLICT DO NOTHING` vào file SQL.
- **Claude (`Claude Sonnet 5.5`):** Tham khảo so sánh Elastic Beanstalk vs ECS và cách khắc phục lỗi không nhận diện lệnh `aws` trên Windows. Nhóm đối chiếu giới hạn EC2/EBS của đề bài để chốt `t3.small` và `db.t3.micro`, tự cài đặt AWS CLI v2 và viết thêm kịch bản `cleanup-foundation.ps1` làm rỗng S3 object versions trước khi xóa Stack.
- **Gemini (`Gemini 4 Hydrogen`):** Tham khảo bố cục báo cáo Tuần 1, danh mục ảnh minh chứng cần chụp và gợi ý thành phần vẽ sơ đồ. Nhóm tự tìm hiểu tài liệu AWS để thiết kế và vẽ hoàn chỉnh 3 sơ đồ trên Draw.io Desktop, định dạng lại toàn bộ báo cáo và rà soát khớp với triển khai thực tế.

---

## 5. Kế hoạch tiếp nối Tuần 2
Xem chi tiết kế hoạch triển khai RDS, Elastic Beanstalk và Lambda tại [`../week_2/0-plan.md`](../week_2/0-plan.md).
