# Tài liệu Chuẩn bị Vấn đáp Kỹ thuật (Oral Exam Q&A) - Tuần 4

**Đề tài:** Attendance and Payroll System for Small Enterprises (Group: Domain Apps)  
**Thành viên nhóm:** Trương Gia Kiệt (`24110032`) — Tạ Thùy Phương Vy (`24110069`)  
**Môi trường triển khai:** AWS Academy Learner Lab — Region `us-east-1` (`Account ID: 206520655652`)  
**Thẻ quản lý (Tags):** `Project = AttendancePayroll` | `Owner = 24110069_24110032`

Tài liệu này tổng hợp các câu hỏi trọng tâm về kiến trúc, bảo mật, mã nguồn và vận hành xuyên suốt 4 tuần nhằm giúp cả hai thành viên giải thích rõ ràng mọi cấu hình và đoạn mã trong buổi vấn đáp.

---

## 1. Kiến trúc mạng, IAM Learner Lab và Tối ưu chi phí

### Câu 1: Vì sao nhóm dùng `LabRole` / `LabInstanceProfile` mà không tạo IAM User hay IAM Role riêng?
- **Giải thích:** Môi trường AWS Academy Learner Lab giới hạn quyền IAM, không cho phép sinh viên tự tạo IAM User/Role mới nhằm tránh leo thang đặc quyền.
- **Cách áp dụng trong dự án:**
  - Elastic Beanstalk (`attendance-payroll-env`) sử dụng `LabInstanceProfile` để EC2 có quyền gọi AWS KMS (`kms:Encrypt`, `kms:Decrypt`), AWS Lambda (`lambda:InvokeFunction`) và tạo Pre-signed URL trên Amazon S3.
  - AWS Lambda (`attendance-payroll-pdf-generator`) sử dụng `LabRole` để ghi file PDF vào S3 (`s3:PutObject`), mã hóa với KMS (`kms:GenerateDataKey`) và gửi thông báo qua SNS (`sns:Publish`).

### Câu 2: Vì sao nhóm chọn Elastic Beanstalk cấu hình `Single instance` thay vì Load Balancer + Auto Scaling, và không tạo NAT Gateway?
- **Tối ưu chi phí:** Trong ngân sách tối đa `50 USD` của Learner Lab, việc dựng NAT Gateway (`~0.045 USD/giờ` + cước xử lý dữ liệu) và Application Load Balancer (`~0.0225 USD/giờ`) sẽ làm tăng chi phí nền liên tục ngay cả khi không có lưu lượng.
- **Kiến trúc thực tế:** Nhóm triển khai Elastic Beanstalk dạng `Single instance` (`t3.micro` hoặc `t3.small`) đặt ở Public Subnet có Elastic IP, kết nối trực tiếp tới Amazon RDS (`attendance-payroll-db`) nằm trong Private Subnets qua Security Group nội bộ.

### Câu 3: Khi bật lại phiên Learner Lab mới, vì sao có lúc Web App bị `ERR_CONNECTION_REFUSED` dù RDS đã Start?
- **Nguyên nhân thực tế gặp ở Tuần 4 Ngày 1:** Khi Learner Lab khởi động lại phiên, EC2 của Elastic Beanstalk (`i-03d5a86168dc794a8`) boot lên trước thời điểm RDS (`attendance-payroll-db`) được Start từ `Stopped temporarily` lên `Available`. Quá trình `eb-cfn-init` chạy lỗi ở lần boot đầu nên nginx/gunicorn chưa mở cổng `80`, trong khi Basic health reporting của EB chỉ kiểm tra trạng thái EC2 nên vẫn báo `Green`.
- **Cách khắc phục chuẩn:** Luôn bật RDS (`manage-session.ps1 -Action start`) lên `Available` trước; nếu EC2 đã boot trước đó và bị lỗi cổng `80`, thực hiện reboot EC2 instance để `eb-cfn-init` chạy lại sạch (`Completed EB Bootstrapping Script`).

---

## 2. Bảo mật dữ liệu: KMS Ciphertext, SSE-KMS, SigV4 và CloudWatch

### Câu 4: Phân biệt mã hóa `KMS ciphertext` trong ứng dụng với `SSE-KMS` trên S3 và `Encryption at rest` trên RDS?
Nhóm áp dụng **3 lớp bảo vệ dữ liệu** bổ sung cho nhau:
1. **Mã hóa cấp trường dữ liệu (`KMS ciphertext` ở tầng ứng dụng):** Trong `week_2/webapp/services/kms_service.py`, hai hàm `encrypt_sensitive_text()` và `decrypt_sensitive_text()` gọi trực tiếp `boto3.client("kms").encrypt(...)` và `.decrypt(...)` cho 2 cột nhạy cảm là mã số thuế (`tax_code_encrypted`) và số tài khoản ngân hàng (`bank_account_encrypted`). Dữ liệu lưu trong bảng `employees` của PostgreSQL có tiền tố `kms:<base64>`, nên ngay cả người có quyền `SELECT` trực tiếp trên DB cũng không đọc được số gốc nếu không có quyền gọi KMS `Decrypt`.
2. **Mã hóa đối tượng trên S3 (`SSE-KMS`):** Trong `week_2/lambda/lambda_function.py`, khi upload phiếu lương PDF lên S3, hàm `s3_client.put_object()` truyền rõ `"ServerSideEncryption": "aws:kms"` và `"SSEKMSKeyId": DEFAULT_KMS_KEY_ARN` để toàn bộ file PDF được mã hóa trên S3 bằng khóa KMS của nhóm (`771d837f-7111-48a6-9711-552fc9f2c28d`).
3. **Mã hóa đĩa lưu trữ RDS (`StorageEncrypted: true`):** Toàn bộ ổ EBS của `attendance-payroll-db` được mã hóa bằng KMS ở tầng lưu trữ.

### Câu 5: Vì sao phải truyền `signature_version="s3v4"` khi tạo Pre-signed URL tải phiếu lương PDF?
- **Vấn đề:** Ở `week_2/webapp/services/aws_integrations.py`, nếu gọi `boto3.client("s3")` mặc định mà không cấu hình chữ ký, một số trường hợp `generate_presigned_url()` có thể sinh chữ ký SigV2. Tuy nhiên, bucket S3 của nhóm bật mã hóa **`SSE-KMS`**, và AWS S3 **bắt buộc dùng Signature Version 4 (`SigV4`)** mới cho phép tải đối tượng mã hóa bằng KMS (nếu dùng SigV2 sẽ trả lỗi `400 Bad Request` / `InvalidRequest`).
- **Cách xử lý trong code:**
  ```python
  from botocore.config import Config as BotoConfig
  client = boto3.client(
      "s3",
      region_name=Config.AWS_REGION,
      config=BotoConfig(signature_version="s3v4"),
  )
  return client.generate_presigned_url("get_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=expires_in)
  ```
  Nhờ vậy URL tải về luôn chứa `X-Amz-Algorithm=AWS4-HMAC-SHA256` và hết hạn sau `300` giây (`ExpiresIn=300`).

### Câu 6: Vì sao CloudWatch Alarm gửi thông báo sang SNS bị lỗi quyền KMS và cách xử lý `AllowCloudWatchAlarmsUseOfKey`?
- **Nguyên nhân:** SNS Topic `AttendancePayroll-notifications` được cấu hình mã hóa KMS (`KMSMasterKeyId`). Khi CloudWatch Alarm chuyển sang `ALARM` và đẩy thông điệp vào SNS Topic, dịch vụ `cloudwatch.amazonaws.com` cần quyền `kms:Decrypt` và `kms:GenerateDataKey*` trên khóa KMS tương ứng; nếu thiếu sẽ bị từ chối gửi email.
- **Cách xử lý ở Tuần 3:** Bổ sung statement `AllowCloudWatchAlarmsUseOfKey` với `Principal: {"Service": "cloudwatch.amazonaws.com"}` vào KMS Key Policy của khóa `771d837f-7111-48a6-9711-552fc9f2c28d`, sau đó kiểm chứng bằng `aws cloudwatch set-alarm-state` nhận được email thật từ AWS SNS.

### Câu 7: Nhóm bảo mật kết nối RDS và S3 như thế nào?
- **Amazon RDS:** Đặt trong Private Subnets (không có Public IP). `RDSSecurityGroup` (`sg-05b3d92371ca46cf8`) chỉ mở Inbound TCP cổng `5432` từ đúng Security Group của Elastic Beanstalk (`sg-0192b6f931bea44dd`), không mở `0.0.0.0/0`.
- **Amazon S3:** Bật `Block all public access: On` ở mức bucket (`206520655652-attendance-payroll-payslips-us-east-1`), người dùng cuối chỉ xem/tải phiếu lương qua Pre-signed URL có thời hạn `300` giây sau khi đã đăng nhập và qua kiểm tra phân quyền trên Backend.

---

## 3. Infrastructure as Code (CloudFormation) và Tự động hóa PowerShell

### Câu 8: Trong `week_3/iac/platform-monitoring-week3.yaml`, vì sao nhóm dùng `Parameters` truyền từ Stack Tuần 1 thay vì `!ImportValue`?
- **Lý do kỹ thuật:** `!ImportValue` tạo ràng buộc cứng (`Cross-stack reference`) giữa Stack Tuần 1 và Stack Tuần 3 — nếu Stack Tuần 3 đang dùng một giá trị export từ Stack Tuần 1 thì CloudFormation sẽ chặn mọi thao tác cập nhật hoặc xóa giá trị export đó ở Stack Tuần 1.
- **Giải pháp của nhóm:** Khai báo các tham số `DBSubnetGroupName`, `RDSSecurityGroupId`, `KMSKeyArn`, `PaySlipBucketName`, `SNSTopicArn` dưới dạng `Parameters` (truyền từ `Outputs` của Stack Tuần 1 lúc chạy `validate-and-deploy-week3.ps1`), kết hợp `NoEcho: true` cho `DBPassword` để không lộ mật khẩu trong log hay template.

### Câu 9: Tham số `ResourceSuffix: -iac` và việc bỏ `Tags` khỏi `AWS::CloudWatch::Dashboard` giải quyết vấn đề gì?
- **`ResourceSuffix: -iac`:** Khi kiểm thử deploy stack `attendance-payroll-week3-iac` ở Tuần 3, tài nguyên thật của Tuần 2 (`attendance-payroll-db`, `attendance-payroll-pdf-generator`, `AttendancePayroll-Dashboard`) vẫn đang tồn tại. Nhờ gắn hậu tố `-iac` cho tên tài nguyên tạo mới trong stack test, CloudFormation deploy song song thành công (`CREATE_COMPLETE` với `8` Outputs) mà không gặp lỗi `AlreadyExists` hay ghi đè tài nguyên đang chạy.
- **Không gắn `Tags` cho `AWS::CloudWatch::Dashboard`:** Tài nguyên `AWS::CloudWatch::Dashboard` trong CloudFormation không hỗ trợ thuộc tính `Tags` (nếu khai báo sẽ báo lỗi validation khi deploy), nên nhóm chỉ gắn `Tags` (`Project`, `Owner`) cho RDS, Lambda và 3 CloudWatch Alarms.

### Câu 10: Các kịch bản PowerShell của nhóm hoạt động theo quy trình nào để đảm bảo "quay xong mới dọn" và tối ưu chi phí?
- `week_3/scripts/validate-and-deploy-week3.ps1`: Kiểm tra hợp lệ template (`validate-template`), tự đóng gói và upload `payslip_lambda.zip` lên S3 rồi deploy stack test `attendance-payroll-week3-iac`.
- `week_3/scripts/manage-session.ps1`: Nhận tham số `-Action start` hoặc `-Action stop` để bật lại RDS đầu phiên làm việc và dừng RDS (`stop-db-instance`) ngay khi kết thúc phiên nhằm tránh tính cước giờ chạy RDS liên tục.
- `week_3/scripts/cleanup-week3.ps1` & `week_4/scripts/cleanup-final.ps1`: Xóa stack test `attendance-payroll-week3-iac` (đưa về `DELETE_COMPLETE`), kiểm tra trạng thái EC2/EB và dừng/dọn tài nguyên cuối kỳ **chỉ sau khi đã quay xong Video Demo và chụp xong Cost Explorer**.
