import os


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-in-eb")
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

    # Cau hinh DB: mac dinh dung PostgreSQL (Amazon RDS); khi test local co the bat USE_SQLITE=1
    USE_SQLITE = os.getenv("USE_SQLITE", "0") == "1"
    SQLITE_PATH = os.getenv("SQLITE_PATH", "local_dev.db")

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "attendance_payroll")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    # Cau hinh cac dich vu AWS
    S3_PAYSLIP_BUCKET = os.getenv("S3_PAYSLIP_BUCKET", "")
    KMS_KEY_ARN = os.getenv("KMS_KEY_ARN", "")
    SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "")
    LAMBDA_FUNCTION_NAME = os.getenv("LAMBDA_FUNCTION_NAME", "attendance-payroll-pdf-generator")
