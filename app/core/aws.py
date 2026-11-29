import boto3

from app.core.config import settings


def criar_cliente_s3():
    return boto3.client(
        "s3",
        region_name=settings.aws_region,
    )


def criar_cliente_ssm():
    return boto3.client(
        "ssm",
        region_name=settings.aws_region,
    )


def criar_cliente_bedrock():
    return boto3.client(
        "bedrock-runtime",
        region_name=settings.aws_region,
    )
