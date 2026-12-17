import json
from config import Config


def invoke_payslip_lambda(payload):
    if Config.USE_SQLITE or not Config.LAMBDA_FUNCTION_NAME:
        # Che do test local khi chua deploy Lambda len AWS
        emp_code = payload.get("employee_code", "NV")
        ym = f"{payload.get('pay_year')}-{int(payload.get('pay_month', 1)):02d}"
        return {
            "s3_bucket": Config.S3_PAYSLIP_BUCKET or "local-mock-bucket",
            "s3_object_key": f"payslips/{ym}/{emp_code}.pdf",
            "mocked": True,
        }

    import boto3
    client = boto3.client("lambda", region_name=Config.AWS_REGION)
    resp = client.invoke(
        FunctionName=Config.LAMBDA_FUNCTION_NAME,
        InvocationType="RequestResponse",
        Payload=json.dumps(payload).encode("utf-8"),
    )
    raw = resp["Payload"].read().decode("utf-8")
    data = json.loads(raw) if raw else {}
    if isinstance(data.get("body"), str):
        data = json.loads(data["body"])
    return data


def generate_payslip_presigned_url(bucket, key, expires_in=300):
    if Config.USE_SQLITE or not bucket or bucket == "local-mock-bucket":
        return f"/local-mock-download/{key}"

    import boto3
    from botocore.config import Config as BotoConfig
    client = boto3.client(
        "s3",
        region_name=Config.AWS_REGION,
        config=BotoConfig(signature_version="s3v4"),
    )
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=expires_in,
    )
