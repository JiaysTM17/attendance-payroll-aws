-- Cac cau truy van kiem tra nghiep vu cham cong & tinh luong (Tuan 1)
-- Nguoi thuc hien: Truong Gia Kiet (24110032)

SELECT e.employee_code, e.full_name, e.role, d.department_name, e.base_salary, e.dependents_count
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id
ORDER BY e.employee_id;

SELECT
    e.employee_code,
    e.full_name,
    COUNT(a.attendance_id) FILTER (WHERE a.status IN ('PRESENT', 'LATE')) AS working_days,
    COALESCE(SUM(a.overtime_hours), 0) AS total_overtime_hours
FROM employees e
LEFT JOIN attendance_records a
    ON e.employee_id = a.employee_id
    AND EXTRACT(MONTH FROM a.work_date) = 12
    AND EXTRACT(YEAR FROM a.work_date) = 2026
GROUP BY e.employee_id, e.employee_code, e.full_name
ORDER BY e.employee_code;

SELECT rule_name, effective_from, standard_working_days, overtime_multiplier,
       si_employee_rate, hi_employee_rate, ui_employee_rate,
       personal_deduction, dependent_deduction, tax_brackets_json
FROM payroll_rules
WHERE is_active = TRUE;
