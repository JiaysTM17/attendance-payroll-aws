import base64
from config import Config


def encrypt_sensitive_text(plain_text):
    if not plain_text:
        return None
    if Config.USE_SQLITE or not Config.KMS_KEY_ARN:
        encoded = base64.b64encode(plain_text.encode("utf-8")).decode("ascii")
        return f"local_kms:{encoded}"

    import boto3
    from botocore.exceptions import BotoCoreError, ClientError

    try:
        client = boto3.client("kms", region_name=Config.AWS_REGION)
        resp = client.encrypt(
            KeyId=Config.KMS_KEY_ARN,
            Plaintext=plain_text.encode("utf-8"),
        )
        blob = base64.b64encode(resp["CiphertextBlob"]).decode("ascii")
        return f"kms:{blob}"
    except (BotoCoreError, ClientError) as exc:
        raise RuntimeError(f"Loi ma hoa KMS: {exc}") from exc


def decrypt_sensitive_text(cipher_text):
    if not cipher_text:
        return None
    if cipher_text.startswith("local_kms:"):
        raw = cipher_text.split("local_kms:", 1)[1]
        return base64.b64decode(raw.encode("ascii")).decode("utf-8")
    if cipher_text.startswith("kms:"):
        import boto3
        raw = cipher_text.split("kms:", 1)[1]
        client = boto3.client("kms", region_name=Config.AWS_REGION)
        resp = client.decrypt(CiphertextBlob=base64.b64decode(raw.encode("ascii")))
        return resp["Plaintext"].decode("utf-8")
    return cipher_text
