import json
import sqlite3
from datetime import date, datetime
from decimal import Decimal
from werkzeug.security import generate_password_hash
from config import Config
from services.kms_service import encrypt_sensitive_text


def _normalize_row(row):
    out = {}
    for k, v in dict(row).items():
        if isinstance(v, Decimal):
            out[k] = float(v)
        elif isinstance(v, (datetime, date)):
            out[k] = v.isoformat()
        else:
            out[k] = v
    return out


class DBWrapper:
    def __init__(self):
        self.is_sqlite = Config.USE_SQLITE
        if self.is_sqlite:
            self.conn = sqlite3.connect(Config.SQLITE_PATH)
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA foreign_keys = ON")
        else:
            import psycopg2
            from psycopg2.extras import RealDictCursor
            self.conn = psycopg2.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                dbname=Config.DB_NAME,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                cursor_factory=RealDictCursor,
                connect_timeout=10,
            )

    def _fmt(self, query):
        if self.is_sqlite:
            return query.replace("%s", "?")
        return query

    def fetch_all(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(self._fmt(query), params)
        rows = cur.fetchall()
        cur.close()
        return [_normalize_row(r) for r in rows]

    def fetch_one(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(self._fmt(query), params)
        row = cur.fetchone()
        cur.close()
        return _normalize_row(row) if row else None

    def execute(self, query, params=()):
        cur = self.conn.cursor()
        cur.execute(self._fmt(query), params)
        last_id = None
        if self.is_sqlite:
            last_id = cur.lastrowid
        cur.close()
        self.conn.commit()
        return last_id

    def execute_returning_id(self, query_pg, query_sqlite, params=()):
        cur = self.conn.cursor()
        if self.is_sqlite:
            cur.execute(query_sqlite, params)
            new_id = cur.lastrowid
        else:
            cur.execute(query_pg, params)
            row = cur.fetchone()
            new_id = list(row.values())[0] if row else None
        cur.close()
        self.conn.commit()
        return new_id

    def close(self):
        self.conn.close()


def get_db():
    return DBWrapper()


def init_db_if_needed():
    db = get_db()
    try:
        if db.is_sqlite:
            ddl = """
            CREATE TABLE IF NOT EXISTS departments (
                department_id INTEGER PRIMARY KEY AUTOINCREMENT,
                department_code TEXT NOT NULL UNIQUE,
                department_name TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS employees (
                employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_code TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('HR', 'EMPLOYEE')),
                department_id INTEGER REFERENCES departments(department_id) ON DELETE SET NULL,
                base_salary REAL NOT NULL CHECK (base_salary >= 0),
                dependents_count INTEGER NOT NULL DEFAULT 0,
                tax_code_encrypted TEXT,
                bank_account_encrypted TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                joined_date TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS attendance_records (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
                work_date TEXT NOT NULL,
                check_in_time TEXT,
                check_out_time TEXT,
                worked_hours REAL DEFAULT 0,
                overtime_hours REAL DEFAULT 0,
                status TEXT NOT NULL CHECK (status IN ('PRESENT', 'LATE', 'ABSENT', 'ON_LEAVE')),
                note TEXT,
                UNIQUE (employee_id, work_date)
            );
            CREATE TABLE IF NOT EXISTS leave_requests (
                leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
                leave_type TEXT NOT NULL CHECK (leave_type IN ('ANNUAL', 'SICK', 'UNPAID', 'OTHER')),
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                reason TEXT,
                status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
                approved_by INTEGER REFERENCES employees(employee_id) ON DELETE SET NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS payroll_rules (
                rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_name TEXT NOT NULL UNIQUE,
                effective_from TEXT NOT NULL,
                standard_working_days INTEGER NOT NULL DEFAULT 22,
                overtime_multiplier REAL NOT NULL DEFAULT 1.50,
                si_employee_rate REAL NOT NULL DEFAULT 0.0800,
                hi_employee_rate REAL NOT NULL DEFAULT 0.0150,
                ui_employee_rate REAL NOT NULL DEFAULT 0.0100,
                personal_deduction REAL NOT NULL DEFAULT 11000000,
                dependent_deduction REAL NOT NULL DEFAULT 4400000,
                tax_brackets_json TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS payroll_runs (
                payroll_run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                pay_month INTEGER NOT NULL,
                pay_year INTEGER NOT NULL,
                rule_id INTEGER NOT NULL REFERENCES payroll_rules(rule_id),
                run_by INTEGER REFERENCES employees(employee_id) ON DELETE SET NULL,
                status TEXT NOT NULL DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'FINALIZED')),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (pay_month, pay_year)
            );
            CREATE TABLE IF NOT EXISTS payslips (
                payslip_id INTEGER PRIMARY KEY AUTOINCREMENT,
                payroll_run_id INTEGER NOT NULL REFERENCES payroll_runs(payroll_run_id) ON DELETE CASCADE,
                employee_id INTEGER NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
                working_days REAL NOT NULL DEFAULT 0,
                overtime_hours REAL NOT NULL DEFAULT 0,
                gross_salary REAL NOT NULL,
                social_insurance REAL NOT NULL,
                personal_income_tax REAL NOT NULL,
                net_salary REAL NOT NULL,
                s3_bucket TEXT,
                s3_object_key TEXT,
                pdf_generated_at TEXT,
                notified_at TEXT,
                UNIQUE (payroll_run_id, employee_id)
            );
            """
            db.conn.executescript(ddl)
            db.conn.commit()
        else:
            ddl_pg = """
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
                dependents_count INT NOT NULL DEFAULT 0,
                tax_code_encrypted TEXT,
                bank_account_encrypted TEXT,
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
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS payroll_rules (
                rule_id SERIAL PRIMARY KEY,
                rule_name VARCHAR(100) NOT NULL UNIQUE,
                effective_from DATE NOT NULL,
                standard_working_days INT NOT NULL DEFAULT 22,
                overtime_multiplier NUMERIC(4, 2) NOT NULL DEFAULT 1.50,
                si_employee_rate NUMERIC(5, 4) NOT NULL DEFAULT 0.0800,
                hi_employee_rate NUMERIC(5, 4) NOT NULL DEFAULT 0.0150,
                ui_employee_rate NUMERIC(5, 4) NOT NULL DEFAULT 0.0100,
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
            """
            cur = db.conn.cursor()
            cur.execute(ddl_pg)
            cur.close()
            db.conn.commit()

        # Seed phong ban neu chua co
        if not db.fetch_one("SELECT department_id FROM departments LIMIT 1"):
            for code, name in [("HR", "Phong Nhan Su"), ("IT", "Phong Ky Thuat"), ("KT", "Phong Ke Toan")]:
                db.execute("INSERT INTO departments (department_code, department_name) VALUES (%s, %s)", (code, name))

        # Seed quy tac luong mac dinh
        if not db.fetch_one("SELECT rule_id FROM payroll_rules LIMIT 1"):
            brackets = json.dumps([
                {"up_to": 5000000, "rate": 0.05},
                {"up_to": 10000000, "rate": 0.10},
                {"up_to": 18000000, "rate": 0.15},
                {"up_to": 32000000, "rate": 0.20},
                {"up_to": 52000000, "rate": 0.25},
                {"up_to": 80000000, "rate": 0.30},
                {"up_to": None, "rate": 0.35},
            ])
            db.execute(
                """INSERT INTO payroll_rules (
                    rule_name, effective_from, standard_working_days, overtime_multiplier,
                    si_employee_rate, hi_employee_rate, ui_employee_rate,
                    personal_deduction, dependent_deduction, tax_brackets_json, is_active
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                ("Standard Vietnam Payroll Rule 2026", "2026-01-01", 22, 1.5, 0.08, 0.015, 0.01, 11000000, 4400000, brackets, True if not db.is_sqlite else 1),
            )

        # Seed nhan vien mau (mat khau mac dinh: 123456)
        if not db.fetch_one("SELECT employee_id FROM employees LIMIT 1"):
            hr_dept = db.fetch_one("SELECT department_id FROM departments WHERE department_code = %s", ("HR",))
            it_dept = db.fetch_one("SELECT department_id FROM departments WHERE department_code = %s", ("IT",))
            pw_hash = generate_password_hash("123456")
            samples = [
                ("NV001", "Nguyen Minh Anh", "hr.demo@smallbiz.local", pw_hash, "HR", hr_dept["department_id"], 18000000, 1, "8012345678", "19035678901234", "2025-03-01"),
                ("NV002", "Tran Quoc Bao", "bao.tq@smallbiz.local", pw_hash, "EMPLOYEE", it_dept["department_id"], 22000000, 0, "8023456789", "19035678905678", "2025-05-15"),
            ]
            for emp_code, name, email, pwh, role, did, sal, dep, mst, stk, jdate in samples:
                db.execute(
                    """INSERT INTO employees (
                        employee_code, full_name, email, password_hash, role,
                        department_id, base_salary, dependents_count,
                        tax_code_encrypted, bank_account_encrypted, is_active, joined_date
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (emp_code, name, email, pwh, role, did, sal, dep, encrypt_sensitive_text(mst), encrypt_sensitive_text(stk), True if not db.is_sqlite else 1, jdate),
                )
    finally:
        db.close()
