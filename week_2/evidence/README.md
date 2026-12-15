# Minh chứng triển khai Tuần 2 - Amazon RDS PostgreSQL (`us-east-1`)

Thư mục lưu ảnh chụp thực tế trên AWS Management Console (`Account ID: 206520655652`, Region `us-east-1`) cho phần hạ tầng cơ sở dữ liệu của **Trương Gia Kiệt (`24110032`)**.

| Tệp ảnh | Mô tả minh chứng |
| :--- | :--- |
| [`rds_databases_list.png`](./rds_databases_list.png) | Danh sách RDS Databases hiển thị `attendance-payroll-db` trạng thái `Available`, Engine `PostgreSQL`, Region/AZ `us-east-1b` và Account ID `2065-2065-5652`. |
| [`rds_connectivity_security.png`](./rds_connectivity_security.png) | Tab **Connectivity & security** hiển thị Endpoint `attendance-payroll-db.ciktmgz5afwt.us-east-1.rds.amazonaws.com`, Port `5432`, VPC `AttendancePayroll-vpc`, Private Subnet group, `Publicly accessible: No` và Security Group `sg-05b3d92371ca46cf8`. |
| [`rds_configuration_kms.png`](./rds_configuration_kms.png) | Tab **Configuration** xác nhận `DB instance ID: attendance-payroll-db`, `Engine version: 18.3`, `db.t3.micro`, `Storage: 20 GiB (gp3)`, `Encryption: Enabled` với KMS Key `AttendancePayroll-kms-key`. |
| [`rds_tags.png`](./rds_tags.png) | Tab **Tags** xác nhận gắn đủ 3 thẻ quản lý: `Project = AttendancePayroll`, `Owner = 24110069_24110032`, `Name = attendance-payroll-db`. |
