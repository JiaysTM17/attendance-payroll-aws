import os
from datetime import datetime, timezone
from functools import wraps
from flask import Flask, jsonify, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from services.aws_integrations import generate_payslip_presigned_url, invoke_payslip_lambda
from services.db import get_db, init_db_if_needed
from services.kms_service import decrypt_sensitive_text, encrypt_sensitive_text
from services.payroll_service import compute_employee_payroll

application = Flask(__name__)
application.config.from_object(Config)
app = application


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return jsonify({"error": "Chua dang nhap"}), 401
        return fn(*args, **kwargs)
    return wrapper


def hr_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = session.get("user")
        if not user:
            return jsonify({"error": "Chua dang nhap"}), 401
        if user.get("role") != "HR":
            return jsonify({"error": "Chi bo phan HR moi co quyen thuc hien"}), 403
        return fn(*args, **kwargs)
    return wrapper


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "attendance-payroll-webapp"}), 200


@app.route("/")
def index():
    tpl_path = os.path.join(app.root_path, "templates", "index.html")
    if os.path.exists(tpl_path):
        return render_template("index.html")
    return jsonify({"message": "Attendance & Payroll API is running", "health": "/health"}), 200


# --- 1. XAC THUC & PHAN QUYEN RBAC ---
@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify({"error": "Thieu email hoac mat khau"}), 400

    db = get_db()
    try:
        emp = db.fetch_one("SELECT * FROM employees WHERE LOWER(email) = %s AND is_active = %s", (email, True if not db.is_sqlite else 1))
        if not emp or not check_password_hash(emp["password_hash"], password):
            return jsonify({"error": "Sai email hoac mat khau"}), 401

        session["user"] = {
            "employee_id": emp["employee_id"],
            "employee_code": emp["employee_code"],
            "full_name": emp["full_name"],
            "email": emp["email"],
            "role": emp["role"],
        }
        return jsonify({"user": session["user"]}), 200
    finally:
        db.close()


@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"message": "Da dang xuat"}), 200


@app.route("/api/auth/me", methods=["GET"])
@login_required
def me():
    return jsonify({"user": session["user"]}), 200


# --- 2. PHONG BAN & NHAN VIEN (HR) ---
@app.route("/api/departments", methods=["GET"])
@login_required
def list_departments():
    db = get_db()
    try:
        rows = db.fetch_all("SELECT department_id, department_code, department_name FROM departments ORDER BY department_id")
        return jsonify({"departments": rows}), 200
    finally:
        db.close()


@app.route("/api/employees", methods=["GET"])
@hr_required
def list_employees():
    db = get_db()
    try:
        rows = db.fetch_all(
            """SELECT e.employee_id, e.employee_code, e.full_name, e.email, e.role,
                      e.department_id, d.department_name, e.base_salary, e.dependents_count,
                      e.tax_code_encrypted, e.bank_account_encrypted, e.is_active, e.joined_date
               FROM employees e
               LEFT JOIN departments d ON e.department_id = d.department_id
               ORDER BY e.employee_id"""
        )
        for r in rows:
            r["tax_code"] = decrypt_sensitive_text(r.pop("tax_code_encrypted", None))
            r["bank_account"] = decrypt_sensitive_text(r.pop("bank_account_encrypted", None))
        return jsonify({"employees": rows}), 200
    finally:
        db.close()


@app.route("/api/employees", methods=["POST"])
@hr_required
def create_employee():
    data = request.get_json(silent=True) or {}
    required = ("employee_code", "full_name", "email", "password", "role", "base_salary", "joined_date")
    if any(not data.get(k) for k in required):
        return jsonify({"error": "Thieu thong tin bat buoc cua nhan vien"}), 400
    if data["role"] not in ("HR", "EMPLOYEE"):
        return jsonify({"error": "Vai tro chi duoc la HR hoac EMPLOYEE"}), 400

    db = get_db()
    try:
        pw_hash = generate_password_hash(data["password"])
        tax_enc = encrypt_sensitive_text(data.get("tax_code"))
        bank_enc = encrypt_sensitive_text(data.get("bank_account"))
        active_val = True if not db.is_sqlite else 1
        new_id = db.execute_returning_id(
            """INSERT INTO employees (
                employee_code, full_name, email, password_hash, role,
                department_id, base_salary, dependents_count,
                tax_code_encrypted, bank_account_encrypted, is_active, joined_date
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING employee_id""",
            """INSERT INTO employees (
                employee_code, full_name, email, password_hash, role,
                department_id, base_salary, dependents_count,
                tax_code_encrypted, bank_account_encrypted, is_active, joined_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                data["employee_code"],
                data["full_name"],
                data["email"].lower(),
                pw_hash,
                data["role"],
                data.get("department_id"),
                float(data["base_salary"]),
                int(data.get("dependents_count", 0)),
                tax_enc,
                bank_enc,
                active_val,
                data["joined_date"],
            ),
        )
        return jsonify({"employee_id": new_id, "message": "Tao nhan vien thanh cong"}), 201
    finally:
        db.close()


@app.route("/api/employees/<int:emp_id>", methods=["PUT"])
@hr_required
def update_employee(emp_id):
    data = request.get_json(silent=True) or {}
    db = get_db()
    try:
        emp = db.fetch_one("SELECT * FROM employees WHERE employee_id = %s", (emp_id,))
        if not emp:
            return jsonify({"error": "Khong tim thay nhan vien"}), 404

        tax_enc = encrypt_sensitive_text(data["tax_code"]) if data.get("tax_code") else emp["tax_code_encrypted"]
        bank_enc = encrypt_sensitive_text(data["bank_account"]) if data.get("bank_account") else emp["bank_account_encrypted"]
        active_val = emp["is_active"]
        if "is_active" in data:
            active_val = bool(data["is_active"]) if not db.is_sqlite else (1 if data["is_active"] else 0)

        db.execute(
            """UPDATE employees
               SET full_name = %s, role = %s, department_id = %s,
                   base_salary = %s, dependents_count = %s,
                   tax_code_encrypted = %s, bank_account_encrypted = %s, is_active = %s
               WHERE employee_id = %s""",
            (
                data.get("full_name", emp["full_name"]),
                data.get("role", emp["role"]),
                data.get("department_id", emp["department_id"]),
                float(data.get("base_salary", emp["base_salary"])),
                int(data.get("dependents_count", emp["dependents_count"])),
                tax_enc,
                bank_enc,
                active_val,
                emp_id,
            ),
        )
        return jsonify({"employee_id": emp_id, "message": "Cap nhat nhan vien thanh cong"}), 200
    finally:
        db.close()


# --- 3. CHAM CONG (ATTENDANCE) ---
@app.route("/api/attendance/checkin", methods=["POST"])
@login_required
def checkin():
    emp_id = session["user"]["employee_id"]
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    data = request.get_json(silent=True) or {}
    status = data.get("status", "PRESENT")

    db = get_db()
    try:
        existing = db.fetch_one("SELECT attendance_id FROM attendance_records WHERE employee_id = %s AND work_date = %s", (emp_id, today))
        if existing:
            return jsonify({"error": "Hom nay ban da check-in roi"}), 400
        db.execute(
            "INSERT INTO attendance_records (employee_id, work_date, check_in_time, status, note) VALUES (%s, %s, %s, %s, %s)",
            (emp_id, today, now.isoformat(), status, data.get("note")),
        )
        return jsonify({"message": "Check-in thanh cong", "work_date": today}), 201
    finally:
        db.close()


@app.route("/api/attendance/checkout", methods=["POST"])
@login_required
def checkout():
    emp_id = session["user"]["employee_id"]
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    data = request.get_json(silent=True) or {}
    worked_hours = float(data.get("worked_hours", 8.0))
    overtime_hours = float(data.get("overtime_hours", 0.0))

    db = get_db()
    try:
        rec = db.fetch_one("SELECT attendance_id FROM attendance_records WHERE employee_id = %s AND work_date = %s", (emp_id, today))
        if not rec:
            return jsonify({"error": "Chua co du lieu check-in hom nay"}), 404
        db.execute(
            "UPDATE attendance_records SET check_out_time = %s, worked_hours = %s, overtime_hours = %s WHERE attendance_id = %s",
            (now.isoformat(), worked_hours, overtime_hours, rec["attendance_id"]),
        )
        return jsonify({"message": "Check-out thanh cong", "worked_hours": worked_hours, "overtime_hours": overtime_hours}), 200
    finally:
        db.close()


@app.route("/api/attendance", methods=["GET"])
@login_required
def list_attendance():
    user = session["user"]
    db = get_db()
    try:
        if user["role"] == "HR":
            rows = db.fetch_all(
                """SELECT a.*, e.employee_code, e.full_name
                   FROM attendance_records a
                   JOIN employees e ON a.employee_id = e.employee_id
                   ORDER BY a.work_date DESC, a.attendance_id DESC"""
            )
        else:
            rows = db.fetch_all(
                "SELECT * FROM attendance_records WHERE employee_id = %s ORDER BY work_date DESC",
                (user["employee_id"],),
            )
        return jsonify({"records": rows}), 200
    finally:
        db.close()


# --- 4. DON NGHI PHEP (LEAVE REQUESTS) ---
@app.route("/api/leaves", methods=["POST"])
@login_required
def create_leave():
    emp_id = session["user"]["employee_id"]
    data = request.get_json(silent=True) or {}
    if not data.get("leave_type") or not data.get("start_date") or not data.get("end_date"):
        return jsonify({"error": "Thieu thong tin don nghi phep"}), 400
    db = get_db()
    try:
        new_id = db.execute_returning_id(
            "INSERT INTO leave_requests (employee_id, leave_type, start_date, end_date, reason) VALUES (%s, %s, %s, %s, %s) RETURNING leave_id",
            "INSERT INTO leave_requests (employee_id, leave_type, start_date, end_date, reason) VALUES (?, ?, ?, ?, ?)",
            (emp_id, data["leave_type"], data["start_date"], data["end_date"], data.get("reason", "")),
        )
        return jsonify({"leave_id": new_id, "status": "PENDING"}), 201
    finally:
        db.close()


@app.route("/api/leaves", methods=["GET"])
@login_required
def list_leaves():
    user = session["user"]
    db = get_db()
    try:
        if user["role"] == "HR":
            rows = db.fetch_all(
                """SELECT l.*, e.employee_code, e.full_name
                   FROM leave_requests l
                   JOIN employees e ON l.employee_id = e.employee_id
                   ORDER BY l.leave_id DESC"""
            )
        else:
            rows = db.fetch_all("SELECT * FROM leave_requests WHERE employee_id = %s ORDER BY leave_id DESC", (user["employee_id"],))
        return jsonify({"leaves": rows}), 200
    finally:
        db.close()


@app.route("/api/leaves/<int:leave_id>/decision", methods=["PUT"])
@hr_required
def decide_leave(leave_id):
    data = request.get_json(silent=True) or {}
    decision = data.get("status")
    if decision not in ("APPROVED", "REJECTED"):
        return jsonify({"error": "Trang thai chi duoc la APPROVED hoac REJECTED"}), 400
    db = get_db()
    try:
        db.execute(
            "UPDATE leave_requests SET status = %s, approved_by = %s WHERE leave_id = %s",
            (decision, session["user"]["employee_id"], leave_id),
        )
        return jsonify({"leave_id": leave_id, "status": decision}), 200
    finally:
        db.close()


# --- 5. QUY TAC LUONG, TINH LUONG & PHIEU LUONG PDF ---
@app.route("/api/payroll/rules", methods=["GET"])
@hr_required
def get_payroll_rules():
    db = get_db()
    try:
        rows = db.fetch_all("SELECT * FROM payroll_rules ORDER BY rule_id DESC")
        return jsonify({"rules": rows}), 200
    finally:
        db.close()


@app.route("/api/payroll/rules/<int:rule_id>", methods=["PUT"])
@hr_required
def update_payroll_rule(rule_id):
    data = request.get_json(silent=True) or {}
    db = get_db()
    try:
        rule = db.fetch_one("SELECT * FROM payroll_rules WHERE rule_id = %s", (rule_id,))
        if not rule:
            return jsonify({"error": "Khong tim thay quy tac luong"}), 404
        db.execute(
            """UPDATE payroll_rules
               SET standard_working_days = %s, overtime_multiplier = %s,
                   si_employee_rate = %s, hi_employee_rate = %s, ui_employee_rate = %s,
                   personal_deduction = %s, dependent_deduction = %s
               WHERE rule_id = %s""",
            (
                int(data.get("standard_working_days", rule["standard_working_days"])),
                float(data.get("overtime_multiplier", rule["overtime_multiplier"])),
                float(data.get("si_employee_rate", rule["si_employee_rate"])),
                float(data.get("hi_employee_rate", rule["hi_employee_rate"])),
                float(data.get("ui_employee_rate", rule["ui_employee_rate"])),
                float(data.get("personal_deduction", rule["personal_deduction"])),
                float(data.get("dependent_deduction", rule["dependent_deduction"])),
                rule_id,
            ),
        )
        return jsonify({"message": "Cap nhat quy tac luong thanh cong"}), 200
    finally:
        db.close()


@app.route("/api/payroll/runs", methods=["GET"])
@hr_required
def list_payroll_runs():
    db = get_db()
    try:
        rows = db.fetch_all("SELECT * FROM payroll_runs ORDER BY pay_year DESC, pay_month DESC")
        return jsonify({"runs": rows}), 200
    finally:
        db.close()


@app.route("/api/payroll/run", methods=["POST"])
@hr_required
def run_payroll():
    data = request.get_json(silent=True) or {}
    pay_month = int(data.get("pay_month", 0))
    pay_year = int(data.get("pay_year", 0))
    if not (1 <= pay_month <= 12) or pay_year < 2024:
        return jsonify({"error": "Thang hoac nam tinh luong khong hop le"}), 400

    db = get_db()
    try:
        active_val = True if not db.is_sqlite else 1
        rule = db.fetch_one("SELECT * FROM payroll_rules WHERE is_active = %s ORDER BY rule_id DESC LIMIT 1", (active_val,))
        if not rule:
            return jsonify({"error": "Chua co quy tac luong dang hoat dong"}), 400

        existing = db.fetch_one("SELECT payroll_run_id, status FROM payroll_runs WHERE pay_month = %s AND pay_year = %s", (pay_month, pay_year))
        if existing and existing["status"] == "FINALIZED":
            return jsonify({"error": "Bang luong thang nay da chot, khong the tinh lai"}), 400

        if existing:
            run_id = existing["payroll_run_id"]
            db.execute("DELETE FROM payslips WHERE payroll_run_id = %s", (run_id,))
        else:
            run_id = db.execute_returning_id(
                "INSERT INTO payroll_runs (pay_month, pay_year, rule_id, run_by, status) VALUES (%s, %s, %s, %s, 'DRAFT') RETURNING payroll_run_id",
                "INSERT INTO payroll_runs (pay_month, pay_year, rule_id, run_by, status) VALUES (?, ?, ?, ?, 'DRAFT')",
                (pay_month, pay_year, rule["rule_id"], session["user"]["employee_id"]),
            )

        employees = db.fetch_all("SELECT * FROM employees WHERE is_active = %s", (active_val,))
        ym_prefix = f"{pay_year}-{pay_month:02d}-"
        for emp in employees:
            if db.is_sqlite:
                att = db.fetch_one(
                    "SELECT COUNT(*) AS wdays, COALESCE(SUM(overtime_hours), 0) AS ot FROM attendance_records WHERE employee_id = ? AND work_date LIKE ? AND status IN ('PRESENT', 'LATE')",
                    (emp["employee_id"], ym_prefix + "%"),
                )
            else:
                att = db.fetch_one(
                    """SELECT COUNT(*) AS wdays, COALESCE(SUM(overtime_hours), 0) AS ot
                       FROM attendance_records
                       WHERE employee_id = %s AND EXTRACT(MONTH FROM work_date) = %s AND EXTRACT(YEAR FROM work_date) = %s
                         AND status IN ('PRESENT', 'LATE')""",
                    (emp["employee_id"], pay_month, pay_year),
                )
            working_days = float(att["wdays"] or 0)
            overtime_hours = float(att["ot"] or 0)
            calc = compute_employee_payroll(emp["base_salary"], emp["dependents_count"], working_days, overtime_hours, rule)

            db.execute(
                """INSERT INTO payslips (
                    payroll_run_id, employee_id, working_days, overtime_hours,
                    gross_salary, social_insurance, personal_income_tax, net_salary
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (run_id, emp["employee_id"], working_days, overtime_hours, calc["gross_salary"], calc["social_insurance"], calc["personal_income_tax"], calc["net_salary"]),
            )

        slips = db.fetch_all("SELECT * FROM payslips WHERE payroll_run_id = %s", (run_id,))
        return jsonify({"payroll_run_id": run_id, "status": "DRAFT", "payslips": slips}), 201
    finally:
        db.close()


@app.route("/api/payroll/<int:run_id>/finalize", methods=["POST"])
@hr_required
def finalize_payroll(run_id):
    db = get_db()
    try:
        run = db.fetch_one("SELECT * FROM payroll_runs WHERE payroll_run_id = %s", (run_id,))
        if not run:
            return jsonify({"error": "Khong tim thay dot luong"}), 404

        slips = db.fetch_all(
            """SELECT p.*, e.employee_code, e.full_name, e.email
               FROM payslips p
               JOIN employees e ON p.employee_id = e.employee_id
               WHERE p.payroll_run_id = %s""",
            (run_id,),
        )
        now_iso = datetime.now(timezone.utc).isoformat()
        results = []
        for s in slips:
            payload = {
                "payslip_id": s["payslip_id"],
                "employee_code": s["employee_code"],
                "full_name": s["full_name"],
                "email": s["email"],
                "pay_month": run["pay_month"],
                "pay_year": run["pay_year"],
                "working_days": float(s["working_days"]),
                "overtime_hours": float(s["overtime_hours"]),
                "gross_salary": float(s["gross_salary"]),
                "social_insurance": float(s["social_insurance"]),
                "personal_income_tax": float(s["personal_income_tax"]),
                "net_salary": float(s["net_salary"]),
                "s3_bucket": Config.S3_PAYSLIP_BUCKET,
                "sns_topic_arn": Config.SNS_TOPIC_ARN,
            }
            lambda_res = invoke_payslip_lambda(payload)
            s3_bucket = lambda_res.get("s3_bucket") or Config.S3_PAYSLIP_BUCKET
            s3_key = lambda_res.get("s3_object_key")
            db.execute(
                "UPDATE payslips SET s3_bucket = %s, s3_object_key = %s, pdf_generated_at = %s, notified_at = %s WHERE payslip_id = %s",
                (s3_bucket, s3_key, now_iso, now_iso, s["payslip_id"]),
            )
            results.append({"payslip_id": s["payslip_id"], "s3_object_key": s3_key})

        db.execute("UPDATE payroll_runs SET status = 'FINALIZED' WHERE payroll_run_id = %s", (run_id,))
        return jsonify({"payroll_run_id": run_id, "status": "FINALIZED", "generated": results}), 200
    finally:
        db.close()


@app.route("/api/payslips", methods=["GET"])
@login_required
def list_payslips():
    user = session["user"]
    db = get_db()
    try:
        if user["role"] == "HR":
            rows = db.fetch_all(
                """SELECT p.*, r.pay_month, r.pay_year, r.status AS run_status, e.employee_code, e.full_name
                   FROM payslips p
                   JOIN payroll_runs r ON p.payroll_run_id = r.payroll_run_id
                   JOIN employees e ON p.employee_id = e.employee_id
                   ORDER BY r.pay_year DESC, r.pay_month DESC, p.payslip_id DESC"""
            )
        else:
            rows = db.fetch_all(
                """SELECT p.*, r.pay_month, r.pay_year, r.status AS run_status
                   FROM payslips p
                   JOIN payroll_runs r ON p.payroll_run_id = r.payroll_run_id
                   WHERE p.employee_id = %s
                   ORDER BY r.pay_year DESC, r.pay_month DESC""",
                (user["employee_id"],),
            )
        return jsonify({"payslips": rows}), 200
    finally:
        db.close()


@app.route("/api/payslips/<int:payslip_id>/download", methods=["GET"])
@login_required
def download_payslip(payslip_id):
    user = session["user"]
    db = get_db()
    try:
        slip = db.fetch_one("SELECT * FROM payslips WHERE payslip_id = %s", (payslip_id,))
        if not slip:
            return jsonify({"error": "Khong tim thay phieu luong"}), 404
        if user["role"] != "HR" and slip["employee_id"] != user["employee_id"]:
            return jsonify({"error": "Khong co quyen tai phieu luong cua nguoi khac"}), 403
        if not slip.get("s3_object_key"):
            return jsonify({"error": "Phieu luong chua duoc xuat PDF"}), 400

        url = generate_payslip_presigned_url(slip["s3_bucket"], slip["s3_object_key"])
        return jsonify({"download_url": url}), 200
    finally:
        db.close()


# Khoi tao bang & du lieu mau khi ung dung khoi dong lan dau
try:
    init_db_if_needed()
except Exception as exc:
    print(f"DB init deferred: {exc}")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
