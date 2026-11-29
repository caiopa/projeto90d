
from botocore.exceptions import ClientError

from app.core.exceptions import AppException


class S3StorageRepository:

    def __init__(self, s3_client, bucket_name: str):
        self.s3_client = s3_client
        self.bucket_name = bucket_name

    def upload_file(self, key: str, content: bytes) -> str:
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=content,
            )

            return key

        except ClientError as erro:
            raise AppException(
                message="Não foi possível enviar o arquivo para o armazenamento.",
                code="STORAGE_UPLOAD_ERROR",
                status_code=502,
            ) from erro

    def download_file(self, key: str) -> bytes:
        try:
            resposta = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=key,
            )

            return resposta["Body"].read()

        except ClientError as erro:
            raise AppException(
                message="Não foi possível baixar o arquivo do armazenamento.",
                code="STORAGE_DOWNLOAD_ERROR",
                status_code=502,
            ) from erro

    def generate_presigned_url(
        self,
        key: str,
        expiration: int = 300,
    ) -> str:
        try:
            return self.s3_client.generate_presigned_url(
                ClientMethod="get_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": key,
                },
                ExpiresIn=expiration,
            )

        except ClientError as erro:
            raise AppException(
                message="Não foi possível gerar o link temporário do arquivo.",
                code="STORAGE_PRESIGNED_URL_ERROR",
                status_code=502,
            ) from erro
