let currentUser = null;

function showAlert(message, type = "success") {
    const box = document.getElementById("alertBox");
    box.className = `alert alert-${type}`;
    box.textContent = message;
    box.classList.remove("d-none");
    setTimeout(() => box.classList.add("d-none"), 4500);
}

function formatMoney(val) {
    const num = Number(val || 0);
    return num.toLocaleString("vi-VN") + " đ";
}

async function apiFetch(url, options = {}) {
    const res = await fetch(url, {
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", ...(options.headers || {}) },
        ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
        throw new Error(data.error || `Lỗi HTTP ${res.status}`);
    }
    return data;
}

function applyRoleUI(user) {
    currentUser = user;
    const isHR = user && user.role === "HR";
    document.getElementById("loginSection").classList.toggle("d-none", !!user);
    document.getElementById("appSection").classList.toggle("d-none", !user);

    const navUserBox = document.getElementById("navUserBox");
    if (user) {
        navUserBox.style.removeProperty("display");
        document.getElementById("navUserInfo").textContent = `${user.full_name} (${user.employee_code} - ${user.role})`;
    } else {
        navUserBox.setAttribute("style", "display: none !important;");
    }

    document.querySelectorAll(".hr-only").forEach((el) => {
        el.classList.toggle("d-none", !isHR);
    });
}

function switchTab(tabId) {
    document.querySelectorAll("#mainTabs .nav-link").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.tab === tabId);
    });
    document.querySelectorAll(".tab-pane-custom").forEach((pane) => {
        pane.classList.toggle("d-none", pane.id !== tabId);
    });
}

async function loadAttendance() {
    const data = await apiFetch("/api/attendance");
    const tbody = document.getElementById("attendanceTableBody");
    const isHR = currentUser && currentUser.role === "HR";
    tbody.innerHTML = data.records.map((r) => `
        <tr>
            <td>${r.work_date || ""}</td>
            ${isHR ? `<td>${r.employee_code || ""} - ${r.full_name || ""}</td>` : ""}
            <td><span class="badge bg-secondary">${r.status || ""}</span></td>
            <td>${r.worked_hours ?? 0}</td>
            <td>${r.overtime_hours ?? 0}</td>
            <td>${r.note || ""}</td>
        </tr>
    `).join("");
}

async function loadLeaves() {
    const data = await apiFetch("/api/leaves");
    const tbody = document.getElementById("leavesTableBody");
    const isHR = currentUser && currentUser.role === "HR";
    tbody.innerHTML = data.leaves.map((l) => {
        const badge = l.status === "APPROVED" ? "success" : (l.status === "REJECTED" ? "danger" : "warning text-dark");
        const actions = isHR && l.status === "PENDING"
            ? `<button class="btn btn-success btn-sm me-1" onclick="decideLeave(${l.leave_id}, 'APPROVED')">Duyệt</button>
               <button class="btn btn-danger btn-sm" onclick="decideLeave(${l.leave_id}, 'REJECTED')">Từ chối</button>`
            : (isHR ? "-" : "");
        return `
            <tr>
                <td>${l.leave_id}</td>
                ${isHR ? `<td>${l.employee_code || ""} - ${l.full_name || ""}</td>` : ""}
                <td>${l.leave_type}</td>
                <td>${l.start_date}</td>
                <td>${l.end_date}</td>
                <td>${l.reason || ""}</td>
                <td><span class="badge bg-${badge}">${l.status}</span></td>
                ${isHR ? `<td>${actions}</td>` : ""}
            </tr>
        `;
    }).join("");
}

async function decideLeave(leaveId, status) {
    try {
        await apiFetch(`/api/leaves/${leaveId}/decision`, {
            method: "PUT",
            body: JSON.stringify({ status }),
        });
        showAlert(`Đã cập nhật đơn #${leaveId} sang ${status}`);
        await loadLeaves();
    } catch (err) {
        showAlert(err.message, "danger");
    }
}

async function loadPayslips() {
    const data = await apiFetch("/api/payslips");
    const tbody = document.getElementById("payslipsTableBody");
    const isHR = currentUser && currentUser.role === "HR";
    tbody.innerHTML = data.payslips.map((p) => `
        <tr>
            <td>${p.pay_month}/${p.pay_year}</td>
            ${isHR ? `<td>${p.employee_code || ""} - ${p.full_name || ""}</td>` : ""}
            <td>${p.working_days}</td>
            <td>${p.overtime_hours}</td>
            <td>${formatMoney(p.gross_salary)}</td>
            <td>${formatMoney(p.social_insurance)}</td>
            <td>${formatMoney(p.personal_income_tax)}</td>
            <td><strong>${formatMoney(p.net_salary)}</strong></td>
            <td><span class="badge bg-${p.run_status === "FINALIZED" ? "success" : "secondary"}">${p.run_status}</span></td>
            <td>
                ${p.s3_object_key
                    ? `<button class="btn btn-outline-primary btn-sm" onclick="downloadPayslip(${p.payslip_id})">Tải PDF</button>`
                    : `<span class="text-muted small">Chưa xuất</span>`}
            </td>
        </tr>
    `).join("");
}

async function downloadPayslip(payslipId) {
    try {
        const data = await apiFetch(`/api/payslips/${payslipId}/download`);
        window.open(data.download_url, "_blank");
    } catch (err) {
        showAlert(err.message, "danger");
    }
}

async function loadDepartments() {
    const data = await apiFetch("/api/departments");
    const select = document.getElementById("empDept");
    select.innerHTML = data.departments.map((d) =>
        `<option value="${d.department_id}">${d.department_name}</option>`
    ).join("");
}

async function loadEmployees() {
    const data = await apiFetch("/api/employees");
    const tbody = document.getElementById("employeesTableBody");
    tbody.innerHTML = data.employees.map((e) => `
        <tr>
            <td>${e.employee_code}</td>
            <td>${e.full_name}</td>
            <td>${e.email}</td>
            <td><span class="badge bg-info text-dark">${e.role}</span></td>
            <td>${e.department_name || "-"}</td>
            <td>${formatMoney(e.base_salary)}</td>
            <td><code>${e.tax_code || "-"}</code></td>
            <td><code>${e.bank_account || "-"}</code></td>
            <td>
                <button class="btn btn-outline-secondary btn-sm" onclick="promptUpdateSalary(${e.employee_id}, ${e.base_salary})">Sửa</button>
            </td>
        </tr>
    `).join("");
}

async function promptUpdateSalary(empId, oldSalary) {
    const val = prompt("Nhập mức lương cơ bản mới (VNĐ):", oldSalary);
    if (val === null || val.trim() === "") return;
    try {
        await apiFetch(`/api/employees/${empId}`, {
            method: "PUT",
            body: JSON.stringify({ base_salary: Number(val) }),
        });
        showAlert("Đã cập nhật lương nhân viên");
        await loadEmployees();
    } catch (err) {
        showAlert(err.message, "danger");
    }
}

async function loadPayrollRulesAndRuns() {
    const rulesData = await apiFetch("/api/payroll/rules");
    if (rulesData.rules.length > 0) {
        const r = rulesData.rules[0];
        document.getElementById("ruleId").value = r.rule_id;
        document.getElementById("ruleStdDays").value = r.standard_working_days;
        document.getElementById("ruleOtMult").value = r.overtime_multiplier;
        document.getElementById("ruleSi").value = r.si_employee_rate;
        document.getElementById("ruleHi").value = r.hi_employee_rate;
        document.getElementById("ruleUi").value = r.ui_employee_rate;
        document.getElementById("rulePersonalDed").value = r.personal_deduction;
        document.getElementById("ruleDepDed").value = r.dependent_deduction;
    }

    const runsData = await apiFetch("/api/payroll/runs");
    const tbody = document.getElementById("runsTableBody");
    tbody.innerHTML = runsData.runs.map((run) => `
        <tr>
            <td>${run.payroll_run_id}</td>
            <td>${run.pay_month}/${run.pay_year}</td>
            <td><span class="badge bg-${run.status === "FINALIZED" ? "success" : "warning text-dark"}">${run.status}</span></td>
            <td>
                ${run.status === "DRAFT"
                    ? `<button class="btn btn-success btn-sm" onclick="finalizeRun(${run.payroll_run_id})">Chốt lương &amp; Xuất PDF</button>`
                    : `<span class="text-success small">Đã chốt &amp; gửi SNS</span>`}
            </td>
        </tr>
    `).join("");
}

async function finalizeRun(runId) {
    try {
        const res = await apiFetch(`/api/payroll/${runId}/finalize`, { method: "POST" });
        showAlert(`Đã chốt bảng lương #${runId}, xuất ${res.generated.length} phiếu PDF`);
        await loadPayrollRulesAndRuns();
        await loadPayslips();
    } catch (err) {
        showAlert(err.message, "danger");
    }
}

async function loadAllDataForUser(user) {
    await Promise.all([loadAttendance(), loadLeaves(), loadPayslips()]);
    if (user.role === "HR") {
        await Promise.all([loadDepartments(), loadEmployees(), loadPayrollRulesAndRuns()]);
    }
}

document.addEventListener("DOMContentLoaded", async () => {
    document.querySelectorAll("#mainTabs .nav-link").forEach((btn) => {
        btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    document.getElementById("loginForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const email = document.getElementById("loginEmail").value.trim();
            const password = document.getElementById("loginPassword").value;
            const data = await apiFetch("/api/auth/login", {
                method: "POST",
                body: JSON.stringify({ email, password }),
            });
            applyRoleUI(data.user);
            switchTab("tabAttendance");
            await loadAllDataForUser(data.user);
            showAlert("Đăng nhập thành công");
        } catch (err) {
            showAlert(err.message, "danger");
        }
    });

    document.getElementById("btnLogout").addEventListener("click", async () => {
        await apiFetch("/api/auth/logout", { method: "POST" }).catch(() => {});
        applyRoleUI(null);
    });

    document.getElementById("btnCheckin").addEventListener("click", async () => {
        try {
            const note = document.getElementById("attNote").value.trim();
            await apiFetch("/api/attendance/checkin", {
                method: "POST",
                body: JSON.stringify({ note }),
            });
            showAlert("Check-in thành công");
            await loadAttendance();
        } catch (err) {
            showAlert(err.message, "danger");
        }
    });

    document.getElementById("btnCheckout").addEventListener("click", async () => {
        try {
            const worked_hours = Number(document.getElementById("attWorkedHours").value || 8);
            const overtime_hours = Number(document.getElementById("attOtHours").value || 0);
            await apiFetch("/api/attendance/checkout", {
                method: "POST",
                body: JSON.stringify({ worked_hours, overtime_hours }),
            });
            showAlert("Check-out thành công");
            await loadAttendance();
        } catch (err) {
            showAlert(err.message, "danger");
        }
    });

    document.getElementById("leaveForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            await apiFetch("/api/leaves", {
                method: "POST",
                body: JSON.stringify({
                    leave_type: document.getElementById("leaveType").value,
                    start_date: document.getElementById("leaveStart").value,
                    end_date: document.getElementById("leaveEnd").value,
                    reason: document.getElementById("leaveReason").value.trim(),
                }),
            });
            showAlert("Đã gửi đơn nghỉ phép");
            e.target.reset();
            await loadLeaves();
        } catch (err) {
            showAlert(err.message, "danger");
        }
    });

    document.getElementById("employeeForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            await apiFetch("/api/employees", {
                method: "POST",
                body: JSON.stringify({
                    employee_code: document.getElementById("empCode").value.trim(),
                    full_name: document.getElementById("empName").value.trim(),
                    email: document.getElementById("empEmail").value.trim(),
                    password: document.getElementById("empPassword").value,
                    role: document.getElementById("empRole").value,
                    department_id: Number(document.getElementById("empDept").value),
                    base_salary: Number(document.getElementById("empSalary").value),
                    dependents_count: Number(document.getElementById("empDependents").value || 0),
                    tax_code: document.getElementById("empTaxCode").value.trim(),
                    bank_account: document.getElementById("empBankAccount").value.trim(),
                    joined_date: document.getElementById("empJoinedDate").value,
                }),
            });
            showAlert("Đã thêm nhân viên mới");
            e.target.reset();
            await loadEmployees();
        } catch (err) {
            showAlert(err.message, "danger");
        }
    });

    document.getElementById("ruleForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const ruleId = document.getElementById("ruleId").value;
            await apiFetch(`/api/payroll/rules/${ruleId}`, {
                method: "PUT",
                body: JSON.stringify({
                    standard_working_days: Number(document.getElementById("ruleStdDays").value),
                    overtime_multiplier: Number(document.getElementById("ruleOtMult").value),
                    si_employee_rate: Number(document.getElementById("ruleSi").value),
                    hi_employee_rate: Number(document.getElementById("ruleHi").value),
                    ui_employee_rate: Number(document.getElementById("ruleUi").value),
                    personal_deduction: Number(document.getElementById("rulePersonalDed").value),
                    dependent_deduction: Number(document.getElementById("ruleDepDed").value),
                }),
            });
            showAlert("Đã lưu quy tắc tính lương");
        } catch (err) {
            showAlert(err.message, "danger");
        }
    });

    document.getElementById("runPayrollForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const pay_month = Number(document.getElementById("runMonth").value);
            const pay_year = Number(document.getElementById("runYear").value);
            const res = await apiFetch("/api/payroll/run", {
                method: "POST",
                body: JSON.stringify({ pay_month, pay_year }),
            });
            showAlert(`Đã tính lương nháp (${res.payslips.length} nhân viên)`);
            await loadPayrollRulesAndRuns();
            await loadPayslips();
        } catch (err) {
            showAlert(err.message, "danger");
        }
    });

    document.getElementById("btnRefreshAttendance").addEventListener("click", loadAttendance);
    document.getElementById("btnRefreshLeaves").addEventListener("click", loadLeaves);
    document.getElementById("btnRefreshPayslips").addEventListener("click", loadPayslips);
    document.getElementById("btnRefreshEmployees").addEventListener("click", loadEmployees);
    document.getElementById("btnRefreshRuns").addEventListener("click", loadPayrollRulesAndRuns);

    // Kiem tra phien dang nhap hien tai khi tai trang
    try {
        const me = await apiFetch("/api/auth/me");
        applyRoleUI(me.user);
        await loadAllDataForUser(me.user);
    } catch (_) {
        applyRoleUI(null);
    }
});
