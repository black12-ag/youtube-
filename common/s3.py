import boto3
from botocore.exceptions import ClientError
from .config import settings


def get_s3():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key_id,
        aws_secret_access_key=settings.s3_secret_access_key,
        region_name=settings.aws_default_region,
    )


def ensure_bucket():
    s3 = get_s3()
    try:
        s3.head_bucket(Bucket=settings.s3_bucket)
    except ClientError:
        try:
            s3.create_bucket(Bucket=settings.s3_bucket)
        except Exception:
            # In test/local environments without MinIO running, silently ignore
            return s3
    except Exception:
        # In test/local environments without MinIO running, silently ignore
        return s3
    return s3


def put_bytes(key: str, data: bytes, content_type: str = "application/octet-stream"):
    s3 = ensure_bucket()
    s3.put_object(Bucket=settings.s3_bucket, Key=key, Body=data, ContentType=content_type)
    url = f"{settings.s3_endpoint_url}/{settings.s3_bucket}/{key}"
    return url


def put_file(local_path: str, key: str, content_type: str | None = None):
    with open(local_path, "rb") as f:
        data = f.read()
    return put_bytes(key, data, content_type or "application/octet-stream")
