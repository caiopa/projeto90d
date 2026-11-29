from botocore.exceptions import ClientError

from app.core.exceptions import AppException


class ParameterStoreRepository:

    def __init__(self, ssm_client):
        self.ssm_client = ssm_client

    def get_secure_parameter(self, name: str) -> str:
        try:
            resposta = self.ssm_client.get_parameter(
                Name=name,
                WithDecryption=True,
            )

            return resposta["Parameter"]["Value"]

        except ClientError as erro:
            codigo_erro = erro.response["Error"]["Code"]

            if codigo_erro == "ParameterNotFound":
                raise AppException(
                    message="O parâmetro solicitado não foi encontrado.",
                    code="PARAMETER_NOT_FOUND",
                    status_code=404,
                ) from erro

            raise AppException(
                message="Não foi possível ler o parâmetro seguro.",
                code="PARAMETER_STORE_READ_ERROR",
                status_code=502,
            ) from erro
