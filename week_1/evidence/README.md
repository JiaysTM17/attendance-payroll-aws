# Minh chứng triển khai thực tế trên AWS Console (Tuần 1)

Account ID: `2065-2065-5652` | Region: `us-east-1` (N. Virginia)

- `cfn_stack_outputs.png`: CloudFormation Stack `attendance-payroll-week1-foundation` trạng thái `CREATE_COMPLETE` kèm 9 Outputs tại `us-east-1`.
- `vpc_subnets.png`: 04 Subnets (`10.0.1.0/24`, `10.0.2.0/24`, `10.0.11.0/24`, `10.0.12.0/24`) trạng thái `Available` trong VPC `AttendancePayroll-vpc`.
- `ec2_security_groups.png`: Hai Security Groups `AttendancePayroll-webapp-sg` (`sg-0192b6f931bea44dd`) và `AttendancePayroll-rds-sg` (`sg-05b3d92371ca46cf8`).
- `s3_properties_versioning.png`: S3 Bucket `206520655652-attendance-payroll-payslips-us-east-1` tại `us-east-1` đã bật `Bucket Versioning: Enabled`.
- `s3_properties_encryption_kms.png`: Cấu hình mã hóa mặc định `SSE-KMS` trên S3 Bucket trỏ tới Customer Managed Key của dự án.
- `kms_customer_managed_key.png`: Khóa mã hóa `AttendancePayroll-kms-key` (`771d837f-7111-48a6-9711-552fc9f2c28d`) ở trạng thái `Enabled`.
- `sns_topic_tags.png`: SNS Topic `AttendancePayroll-notifications` kèm tab `Tags` (5 tags gồm `Project` và `Owner`).
- `iam_labrole_detail.png`: Chi tiết IAM Role có sẵn `LabRole` (`arn:aws:iam::206520655652:role/LabRole`) sử dụng trong AWS Learner Lab.
- `tag_editor_scp_note.png`: Ghi nhận thực tế trang Tag Editor trên AWS Learner Lab bị giới hạn quyền `resource-explorer:ListResourceTypes` bởi SCP (đã kiểm tra tags trực tiếp qua từng dịch vụ và AWS CLI).
