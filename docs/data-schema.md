# Lược đồ Cơ sở dữ liệu dùng chung (Amazon RDS - PostgreSQL)

Hệ thống sử dụng Amazon RDS (PostgreSQL) đặt trong Private Subnet (`10.0.11.0/24`, `10.0.12.0/24`), bật mã hóa lưu trữ (Encryption at rest) bằng AWS KMS và chỉ cho phép kết nối cổng `5432` từ `WebAppSecurityGroup`.

## Danh sách 7 bảng chính

| Tên bảng | Mục đích | Khóa chính / Khóa ngoại | Ghi chú bảo mật & cấu hình |
| :--- | :--- | :--- | :--- |
| `departments` | Danh mục phòng ban | PK `department_id` | `department_code` duy nhất (`HR`, `IT`, `KT`). |
| `employees` | Hồ sơ nhân viên & phân quyền RBAC | PK `employee_id`, FK `department_id` | `role` (`HR` / `EMPLOYEE`); `tax_code_encrypted` và `bank_account_encrypted` mã hóa qua KMS. |
| `attendance_records` | Dữ liệu chấm công hàng ngày | PK `attendance_id`, FK `employee_id` | Ràng buộc duy nhất `(employee_id, work_date)`. |
| `leave_requests` | Đơn xin nghỉ phép | PK `leave_id`, FK `employee_id`, `approved_by` | Trạng thái `PENDING` / `APPROVED` / `REJECTED`. |
| `payroll_rules` | Quy tắc tính lương cấu hình được | PK `rule_id` | Lưu ngày công chuẩn, hệ số OT, tỷ lệ BHXH/BHYT/BHTN và `tax_brackets_json` (`JSONB`). |
| `payroll_runs` | Đợt chốt lương theo tháng/năm | PK `payroll_run_id`, FK `rule_id`, `run_by` | Ràng buộc duy nhất `(pay_month, pay_year)`. |
| `payslips` | Chi tiết phiếu lương & đường dẫn S3 | PK `payslip_id`, FK `payroll_run_id`, `employee_id` | Lưu `s3_bucket`, `s3_object_key` của tệp PDF trên S3. |

Chi tiết câu lệnh SQL khởi tạo xem tại [`week_1/database/schema-week1.sql`](../week_1/database/schema-week1.sql).
