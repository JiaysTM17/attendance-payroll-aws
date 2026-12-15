import io
import json
import os
import unicodedata
from datetime import datetime, timezone

import boto3
from fpdf import FPDF


DEFAULT_BUCKET = os.getenv(
    "S3_PAYSLIP_BUCKET",
    "206520655652-attendance-payroll-payslips-us-east-1",
)
DEFAULT_SNS_TOPIC = os.getenv(
    "SNS_TOPIC_ARN",
    "arn:aws:sns:us-east-1:206520655652:AttendancePayroll-notifications",
)
DEFAULT_KMS_KEY_ARN = os.getenv("KMS_KEY_ARN", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")


def _ascii_safe(text):
    """Chuyen tieng Viet co dau sang khong dau de tuong thich font Helvetica chuan cua FPDF."""
    if text is None:
        return ""
    s = str(text).replace("đ", "d").replace("Đ", "D")
    normalized = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def _format_vnd(amount):
    return f"{float(amount or 0):,.0f} VND"


def build_payslip_pdf_bytes(payload):
    emp_code = _ascii_safe(payload.get("employee_code", "NV"))
    full_name = _ascii_safe(payload.get("full_name", ""))
    email = _ascii_safe(payload.get("email", ""))
    pay_month = int(payload.get("pay_month", 1))
    pay_year = int(payload.get("pay_year", 2026))
    working_days = float(payload.get("working_days", 0))
    overtime_hours = float(payload.get("overtime_hours", 0))
    gross_salary = float(payload.get("gross_salary", 0))
    social_insurance = float(payload.get("social_insurance", 0))
    pit = float(payload.get("personal_income_tax", 0))
    net_salary = float(payload.get("net_salary", 0))
    payslip_id = payload.get("payslip_id", "-")

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "ATTENDANCE & PAYROLL SYSTEM", ln=True, align="C")
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"PHIEU LUONG THANG {pay_month:02d}/{pay_year}", ln=True, align="C")
    pdf.ln(6)

    pdf.set_font("Helvetica", "", 11)
    info_rows = [
        ("Ma phieu luong", f"#{payslip_id}"),
        ("Ma nhan vien", emp_code),
        ("Ho va ten", full_name),
        ("Email", email),
        ("So ngay cong", f"{working_days:.1f} ngay"),
        ("Gio tang ca (OT)", f"{overtime_hours:.1f} gio"),
    ]
    for label, val in info_rows:
        pdf.cell(60, 8, f"{label}:", border=0)
        pdf.cell(0, 8, str(val), border=0, ln=True)

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(100, 9, "Khoan muc", border=1)
    pdf.cell(0, 9, "So tien", border=1, ln=True, align="R")

    pdf.set_font("Helvetica", "", 11)
    money_rows = [
        ("Luong Gross", _format_vnd(gross_salary)),
        ("Bao hiem (BHXH/BHYT/BHTN)", f"- {_format_vnd(social_insurance)}"),
        ("Thue TNCN", f"- {_format_vnd(pit)}"),
    ]
    for label, val in money_rows:
        pdf.cell(100, 8, label, border=1)
        pdf.cell(0, 8, val, border=1, ln=True, align="R")

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(100, 10, "THUC NHAN (NET SALARY)", border=1)
    pdf.cell(0, 10, _format_vnd(net_salary), border=1, ln=True, align="R")

    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(
        0,
        6,
        f"Generated at {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')} via AWS Lambda",
        ln=True,
    )

    output = pdf.output(dest="S")
    if isinstance(output, (bytes, bytearray)):
        return bytes(output)
    return output.encode("latin-1")


def lambda_handler(event, context):
    if isinstance(event, str):
        payload = json.loads(event)
    elif isinstance(event, dict) and isinstance(event.get("body"), str):
        payload = json.loads(event["body"])
    else:
        payload = event or {}

    emp_code = payload.get("employee_code", "NV")
    pay_month = int(payload.get("pay_month", 1))
    pay_year = int(payload.get("pay_year", 2026))
    s3_bucket = payload.get("s3_bucket") or DEFAULT_BUCKET
    sns_topic_arn = payload.get("sns_topic_arn") or DEFAULT_SNS_TOPIC
    s3_object_key = f"payslips/{pay_year}-{pay_month:02d}/{emp_code}.pdf"

    pdf_bytes = build_payslip_pdf_bytes(payload)

    s3_client = boto3.client("s3", region_name=AWS_REGION)
    put_kwargs = {
        "Bucket": s3_bucket,
        "Key": s3_object_key,
        "Body": io.BytesIO(pdf_bytes),
        "ContentType": "application/pdf",
        "ServerSideEncryption": "aws:kms",
    }
    if DEFAULT_KMS_KEY_ARN:
        put_kwargs["SSEKMSKeyId"] = DEFAULT_KMS_KEY_ARN
    s3_client.put_object(**put_kwargs)

    notified = False
    if sns_topic_arn:
        sns_client = boto3.client("sns", region_name=AWS_REGION)
        msg = (
            f"Phieu luong ky {pay_month:02d}/{pay_year} cho nhan vien "
            f"{payload.get('full_name', emp_code)} ({emp_code}) da duoc xuat.\n"
            f"Luong thuc nhan (Net): {_format_vnd(payload.get('net_salary', 0))}\n"
            f"Tep PDF tren S3: s3://{s3_bucket}/{s3_object_key}"
        )
        sns_client.publish(
            TopicArn=sns_topic_arn,
            Subject=f"[AttendancePayroll] Phieu luong {pay_month:02d}/{pay_year} - {emp_code}",
            Message=msg,
        )
        notified = True

    return {
        "statusCode": 200,
        "s3_bucket": s3_bucket,
        "s3_object_key": s3_object_key,
        "sns_notified": notified,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
