import os
import sys
import tempfile
import unittest

# Bat che do SQLite local test truoc khi import app
TEST_DB = os.path.join(tempfile.gettempdir(), "test_attendance_payroll.db")
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

os.environ["USE_SQLITE"] = "1"
os.environ["SQLITE_PATH"] = TEST_DB
os.environ["FLASK_SECRET_KEY"] = "test-secret"

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app import app  # noqa: E402
from services.db import init_db_if_needed  # noqa: E402
from services.payroll_service import calculate_progressive_tax  # noqa: E402


class TestAttendancePayrollBackend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db_if_needed()
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

    def login(self, email, password="123456"):
        return self.client.post("/api/auth/login", json={"email": email, "password": password})

    def test_01_health(self):
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["status"], "ok")

    def test_02_progressive_tax_calculation(self):
        brackets = [
            {"up_to": 5000000, "rate": 0.05},
            {"up_to": 10000000, "rate": 0.10},
            {"up_to": 18000000, "rate": 0.15},
            {"up_to": None, "rate": 0.35},
        ]
        # 8,000,000 -> 5M * 5% + 3M * 10% = 250,000 + 300,000 = 550,000
        self.assertEqual(calculate_progressive_tax(8000000, brackets), 550000.0)
        self.assertEqual(calculate_progressive_tax(0, brackets), 0.0)

    def test_03_rbac_employee_blocked_from_hr_routes(self):
        r_login = self.login("bao.tq@smallbiz.local")
        self.assertEqual(r_login.status_code, 200)

        r_emp = self.client.get("/api/employees")
        self.assertEqual(r_emp.status_code, 403)

        r_run = self.client.post("/api/payroll/run", json={"pay_month": 12, "pay_year": 2026})
        self.assertEqual(r_run.status_code, 403)

    def test_04_employee_attendance_and_leave_flow(self):
        self.login("bao.tq@smallbiz.local")
        r_in = self.client.post("/api/attendance/checkin", json={"note": "Di lam dung gio"})
        self.assertEqual(r_in.status_code, 201)

        r_out = self.client.post("/api/attendance/checkout", json={"worked_hours": 8.0, "overtime_hours": 2.0})
        self.assertEqual(r_out.status_code, 200)

        r_leave = self.client.post("/api/leaves", json={
            "leave_type": "ANNUAL",
            "start_date": "2026-12-20",
            "end_date": "2026-12-21",
            "reason": "Nghi phep cuoi nam",
        })
        self.assertEqual(r_leave.status_code, 201)
        leave_id = r_leave.get_json()["leave_id"]

        # HR duyet don nghi phep
        self.login("hr.demo@smallbiz.local")
        r_dec = self.client.put(f"/api/leaves/{leave_id}/decision", json={"status": "APPROVED"})
        self.assertEqual(r_dec.status_code, 200)
        self.assertEqual(r_dec.get_json()["status"], "APPROVED")

    def test_05_hr_create_employee_run_and_finalize_payroll(self):
        self.login("hr.demo@smallbiz.local")
        r_new = self.client.post("/api/employees", json={
            "employee_code": "NV003",
            "full_name": "Le Hoang Nam",
            "email": "nam.lh@smallbiz.local",
            "password": "123456",
            "role": "EMPLOYEE",
            "base_salary": 15000000,
            "dependents_count": 1,
            "tax_code": "8099887766",
            "bank_account": "190399887766",
            "joined_date": "2026-01-10",
        })
        self.assertEqual(r_new.status_code, 201)

        # Chay tinh luong thang 12/2026
        r_run = self.client.post("/api/payroll/run", json={"pay_month": 12, "pay_year": 2026})
        self.assertEqual(r_run.status_code, 201)
        run_data = r_run.get_json()
        run_id = run_data["payroll_run_id"]
        self.assertGreaterEqual(len(run_data["payslips"]), 3)

        # Chot luong -> goi Lambda (mock local) & cap nhat s3_object_key
        r_fin = self.client.post(f"/api/payroll/{run_id}/finalize")
        self.assertEqual(r_fin.status_code, 200)
        self.assertEqual(r_fin.get_json()["status"], "FINALIZED")

        # Nhan vien Bao xem va tai phieu luong cua minh
        self.login("bao.tq@smallbiz.local")
        r_slips = self.client.get("/api/payslips")
        self.assertEqual(r_slips.status_code, 200)
        slips = r_slips.get_json()["payslips"]
        self.assertEqual(len(slips), 1)
        r_dl = self.client.get(f"/api/payslips/{slips[0]['payslip_id']}/download")
        self.assertEqual(r_dl.status_code, 200)
        self.assertIn("NV002.pdf", r_dl.get_json()["download_url"])

    def test_06_hr_update_employee_and_list_runs(self):
        self.login("hr.demo@smallbiz.local")
        r_emps = self.client.get("/api/employees")
        self.assertEqual(r_emps.status_code, 200)
        target_id = r_emps.get_json()["employees"][1]["employee_id"]

        r_upd = self.client.put(f"/api/employees/{target_id}", json={"base_salary": 24000000, "dependents_count": 1})
        self.assertEqual(r_upd.status_code, 200)

        r_runs = self.client.get("/api/payroll/runs")
        self.assertEqual(r_runs.status_code, 200)
        self.assertGreaterEqual(len(r_runs.get_json()["runs"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
