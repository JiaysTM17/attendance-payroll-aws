-- Database Schema Design (PostgreSQL on Amazon RDS)
-- Project: Attendance and Payroll System for Small Enterprises (Phase 1)

CREATE TABLE IF NOT EXISTS departments (
    department_id SERIAL PRIMARY KEY,
    department_code VARCHAR(20) NOT NULL UNIQUE,
    department_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS employees (
    employee_id SERIAL PRIMARY KEY,
    employee_code VARCHAR(20) NOT NULL UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('HR', 'EMPLOYEE')),
    department_id INT REFERENCES departments(department_id) ON DELETE SET NULL,
    base_salary NUMERIC(15, 2) NOT NULL CHECK (base_salary >= 0),
    dependents_count INT NOT NULL DEFAULT 0 CHECK (dependents_count >= 0),
    tax_code_encrypted TEXT,          -- Application-level KMS encrypted field
    bank_account_encrypted TEXT,      -- Application-level KMS encrypted field
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    joined_date DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attendance_records (
    attendance_id SERIAL PRIMARY KEY,
    employee_id INT NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    work_date DATE NOT NULL,
    check_in_time TIMESTAMP WITH TIME ZONE,
    check_out_time TIMESTAMP WITH TIME ZONE,
    worked_hours NUMERIC(5, 2) DEFAULT 0,
    overtime_hours NUMERIC(5, 2) DEFAULT 0,
    status VARCHAR(20) NOT NULL CHECK (status IN ('PRESENT', 'LATE', 'ABSENT', 'ON_LEAVE')),
    note TEXT,
    UNIQUE (employee_id, work_date)
);

CREATE TABLE IF NOT EXISTS leave_requests (
    leave_id SERIAL PRIMARY KEY,
    employee_id INT NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    leave_type VARCHAR(30) NOT NULL CHECK (leave_type IN ('ANNUAL', 'SICK', 'UNPAID', 'OTHER')),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
    approved_by INT REFERENCES employees(employee_id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CHECK (end_date >= start_date)
);

-- Configurable Payroll Rules (Social Insurance, Health Insurance, Personal Income Tax)
CREATE TABLE IF NOT EXISTS payroll_rules (
    rule_id SERIAL PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL UNIQUE,
    effective_from DATE NOT NULL,
    standard_working_days INT NOT NULL DEFAULT 22,
    overtime_multiplier NUMERIC(4, 2) NOT NULL DEFAULT 1.50,
    si_employee_rate NUMERIC(5, 4) NOT NULL DEFAULT 0.0800,   -- 8.0% BHXH
    hi_employee_rate NUMERIC(5, 4) NOT NULL DEFAULT 0.0150,   -- 1.5% BHYT
    ui_employee_rate NUMERIC(5, 4) NOT NULL DEFAULT 0.0100,   -- 1.0% BHTN
    personal_deduction NUMERIC(15, 2) NOT NULL DEFAULT 11000000,
    dependent_deduction NUMERIC(15, 2) NOT NULL DEFAULT 4400000,
    tax_brackets_json JSONB NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS payroll_runs (
    payroll_run_id SERIAL PRIMARY KEY,
    pay_month INT NOT NULL CHECK (pay_month BETWEEN 1 AND 12),
    pay_year INT NOT NULL CHECK (pay_year >= 2024),
    rule_id INT NOT NULL REFERENCES payroll_rules(rule_id),
    run_by INT REFERENCES employees(employee_id) ON DELETE SET NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'FINALIZED')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (pay_month, pay_year)
);

CREATE TABLE IF NOT EXISTS payslips (
    payslip_id SERIAL PRIMARY KEY,
    payroll_run_id INT NOT NULL REFERENCES payroll_runs(payroll_run_id) ON DELETE CASCADE,
    employee_id INT NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    working_days NUMERIC(5, 2) NOT NULL DEFAULT 0,
    overtime_hours NUMERIC(5, 2) NOT NULL DEFAULT 0,
    gross_salary NUMERIC(15, 2) NOT NULL,
    social_insurance NUMERIC(15, 2) NOT NULL,
    personal_income_tax NUMERIC(15, 2) NOT NULL,
    net_salary NUMERIC(15, 2) NOT NULL,
    s3_bucket VARCHAR(255),
    s3_object_key VARCHAR(512),
    pdf_generated_at TIMESTAMP WITH TIME ZONE,
    notified_at TIMESTAMP WITH TIME ZONE,
    UNIQUE (payroll_run_id, employee_id)
);

-- Seed Default Configurable Payroll Rule (Vietnam Regulation Simulation)
INSERT INTO payroll_rules (
    rule_name, effective_from, standard_working_days, overtime_multiplier,
    si_employee_rate, hi_employee_rate, ui_employee_rate,
    personal_deduction, dependent_deduction, tax_brackets_json, is_active
) VALUES (
    'Standard Vietnam Payroll Rule 2026',
    '2026-01-01',
    22,
    1.50,
    0.0800,
    0.0150,
    0.0100,
    11000000,
    4400000,
    '[
        {"up_to": 5000000, "rate": 0.05},
        {"up_to": 10000000, "rate": 0.10},
        {"up_to": 18000000, "rate": 0.15},
        {"up_to": 32000000, "rate": 0.20},
        {"up_to": 52000000, "rate": 0.25},
        {"up_to": 80000000, "rate": 0.30},
        {"up_to": null, "rate": 0.35}
    ]'::jsonb,
    TRUE
)
ON CONFLICT (rule_name) DO NOTHING;
