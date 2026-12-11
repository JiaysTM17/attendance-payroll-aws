-- Du lieu mo phong (Simulated data) de test CSDL cham cong - tinh luong
-- Nguoi thuc hien: Truong Gia Kiet (24110032)

INSERT INTO departments (department_code, department_name) VALUES
    ('HR', 'Phong Nhan Su'),
    ('IT', 'Phong Ky Thuat'),
    ('KT', 'Phong Ke Toan')
ON CONFLICT (department_code) DO NOTHING;

INSERT INTO employees (
    employee_code, full_name, email, password_hash, role,
    department_id, base_salary, dependents_count,
    tax_code_encrypted, bank_account_encrypted, joined_date
) VALUES
    ('NV001', 'Nguyen Minh Anh', 'hr.demo@smallbiz.local', 'demo_hash_hr_01', 'HR',
     (SELECT department_id FROM departments WHERE department_code = 'HR'),
     18000000, 1, 'KMS_ENC_MST_001', 'KMS_ENC_STK_001', '2025-03-01'),
    ('NV002', 'Tran Quoc Bao', 'bao.tq@smallbiz.local', 'demo_hash_nv_02', 'EMPLOYEE',
     (SELECT department_id FROM departments WHERE department_code = 'IT'),
     22000000, 0, 'KMS_ENC_MST_002', 'KMS_ENC_STK_002', '2025-05-15'),
    ('NV003', 'Le Hoang Nam', 'nam.lh@smallbiz.local', 'demo_hash_nv_03', 'EMPLOYEE',
     (SELECT department_id FROM departments WHERE department_code = 'IT'),
     15000000, 2, 'KMS_ENC_MST_003', 'KMS_ENC_STK_003', '2025-08-10'),
    ('NV004', 'Pham Thao Nhi', 'nhi.pt@smallbiz.local', 'demo_hash_nv_04', 'EMPLOYEE',
     (SELECT department_id FROM departments WHERE department_code = 'KT'),
     14000000, 0, 'KMS_ENC_MST_004', 'KMS_ENC_STK_004', '2026-01-05')
ON CONFLICT (employee_code) DO NOTHING;

INSERT INTO attendance_records (
    employee_id, work_date, check_in_time, check_out_time, worked_hours, overtime_hours, status, note
) VALUES
    ((SELECT employee_id FROM employees WHERE employee_code = 'NV002'), '2026-12-01', '2026-12-01 08:00:00+07', '2026-12-01 17:30:00+07', 8.0, 1.5, 'PRESENT', 'Tang ca deploy server'),
    ((SELECT employee_id FROM employees WHERE employee_code = 'NV002'), '2026-12-02', '2026-12-02 08:15:00+07', '2026-12-02 17:00:00+07', 7.75, 0, 'LATE', 'Di muon 15 phut'),
    ((SELECT employee_id FROM employees WHERE employee_code = 'NV003'), '2026-12-01', '2026-12-01 08:00:00+07', '2026-12-01 17:00:00+07', 8.0, 0, 'PRESENT', NULL),
    ((SELECT employee_id FROM employees WHERE employee_code = 'NV004'), '2026-12-01', NULL, NULL, 0, 0, 'ON_LEAVE', 'Nghi phep nam')
ON CONFLICT (employee_id, work_date) DO NOTHING;

INSERT INTO leave_requests (
    employee_id, leave_type, start_date, end_date, reason, status, approved_by
)
SELECT
    e.employee_id, 'ANNUAL', '2026-12-01', '2026-12-01', 'Co viec gia dinh', 'APPROVED', hr.employee_id
FROM employees e
JOIN employees hr ON hr.employee_code = 'NV001'
WHERE e.employee_code = 'NV004'
  AND NOT EXISTS (
      SELECT 1 FROM leave_requests lr WHERE lr.employee_id = e.employee_id AND lr.start_date = '2026-12-01'
  );
