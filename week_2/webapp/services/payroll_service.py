import json


def calculate_progressive_tax(taxable_income, brackets):
    if taxable_income <= 0:
        return 0.0

    tax = 0.0
    prev_limit = 0.0
    for b in brackets:
        up_to = b.get("up_to")
        rate = float(b["rate"])
        if up_to is None:
            tax += max(0.0, taxable_income - prev_limit) * rate
            break
        upper = float(up_to)
        if taxable_income > prev_limit:
            taxable_in_bracket = min(taxable_income, upper) - prev_limit
            tax += taxable_in_bracket * rate
        prev_limit = upper
        if taxable_income <= upper:
            break
    return round(tax, 2)


def compute_employee_payroll(base_salary, dependents_count, working_days, overtime_hours, rule):
    base_salary = float(base_salary)
    std_days = float(rule["standard_working_days"])
    ot_mult = float(rule["overtime_multiplier"])

    daily_rate = base_salary / std_days
    hourly_rate = daily_rate / 8.0

    gross_salary = round(daily_rate * float(working_days) + hourly_rate * float(overtime_hours) * ot_mult, 2)

    total_ins_rate = (
        float(rule["si_employee_rate"])
        + float(rule["hi_employee_rate"])
        + float(rule["ui_employee_rate"])
    )
    social_insurance = round(base_salary * total_ins_rate, 2)

    personal_ded = float(rule["personal_deduction"])
    dependent_ded = float(rule["dependent_deduction"]) * int(dependents_count)
    taxable_income = max(0.0, gross_salary - social_insurance - personal_ded - dependent_ded)

    brackets = rule["tax_brackets_json"]
    if isinstance(brackets, str):
        brackets = json.loads(brackets)

    personal_income_tax = calculate_progressive_tax(taxable_income, brackets)
    net_salary = round(gross_salary - social_insurance - personal_income_tax, 2)

    return {
        "gross_salary": gross_salary,
        "social_insurance": social_insurance,
        "personal_income_tax": personal_income_tax,
        "net_salary": net_salary,
    }
