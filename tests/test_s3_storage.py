import boto3
from moto import mock_aws
from app.repositories.s3_storage_repository import S3StorageRepository
import pytest
from botocore.exceptions import ClientError
from app.core.exceptions import AppException
from app.core.aws import criar_cliente_s3


@mock_aws
def test_deve_enviar_arquivo_para_s3():
    # Arrange: prepara o ambiente simulado
    s3 = boto3.client(
        "s3",
        region_name="us-east-2",
    )

    bucket = "meu-bucket-testes"

    s3.create_bucket(
        Bucket=bucket,
        CreateBucketConfiguration={"LocationConstraint": "us-east-2"},
    )

    conteudo = b"Conteudo do meu primeiro arquivo"

    # Act: executa a operação
    s3.put_object(
        Bucket=bucket,
        Key="documentos/arquivo.txt",
        Body=conteudo,
    )

    # Assert: verifica o resultado
    resposta = s3.get_object(
        Bucket=bucket,
        Key="documentos/arquivo.txt",
    )

    assert resposta["Body"].read() == conteudo


@mock_aws
def test_repositorio_deve_enviar_arquivo_para_s3():
    # Arrange: prepara o S3 simulado
    s3 = boto3.client(
        "s3",
        region_name="us-east-2",
    )

    bucket = "meu-bucket-repositorio"

    s3.create_bucket(
        Bucket=bucket,
        CreateBucketConfiguration={"LocationConstraint": "us-east-2"},
    )

    repositorio = S3StorageRepository(
        s3_client=s3,
        bucket_name=bucket,
    )

    conteudo = b"Arquivo enviado pelo repositorio"
    chave = "documentos/arquivo.txt"

    # Act: utiliza nosso repositorio
    resultado = repositorio.upload_file(
        key=chave,
        content=conteudo,
    )

    # Assert: verifica o retorno e o arquivo armazenado
    resposta = s3.get_object(
        Bucket=bucket,
        Key=chave,
    )

    assert resultado == chave
    assert resposta["Body"].read() == conteudo


@mock_aws
def test_repositorio_deve_tratar_erro_quando_bucket_nao_existe():
    # Arrange
    s3 = boto3.client("s3", region_name="us-east-2")

    repositorio = S3StorageRepository(
        s3_client=s3,
        bucket_name="bucket-inexistente",
    )

    # Act / Assert
    with pytest.raises(AppException) as erro:
        repositorio.upload_file(
            key="documentos/arquivo.txt",
            content=b"Conteudo do arquivo",
        )

    assert erro.value.code == "STORAGE_UPLOAD_ERROR"
    assert erro.value.status_code == 502


@mock_aws
def test_repositorio_deve_baixar_arquivo_do_s3():
    # Arrange
    s3 = boto3.client("s3", region_name="us-east-2")
    bucket = "meu-bucket-download"

    s3.create_bucket(
        Bucket=bucket,
        CreateBucketConfiguration={"LocationConstraint": "us-east-2"},
    )

    chave = "documentos/arquivo.txt"
    conteudo = b"Conteudo para testar o download"

    s3.put_object(
        Bucket=bucket,
        Key=chave,
        Body=conteudo,
    )

    repositorio = S3StorageRepository(
        s3_client=s3,
        bucket_name=bucket,
    )

    # Act
    resultado = repositorio.download_file(key=chave)

    # Assert
    assert resultado == conteudo


@mock_aws
def test_repositorio_deve_gerar_url_pre_assinada():
    # Arrange
    s3 = boto3.client("s3", region_name="us-east-2")
    bucket = "meu-bucket-url"

    s3.create_bucket(
        Bucket=bucket,
        CreateBucketConfiguration={"LocationConstraint": "us-east-2"},
    )

    chave = "documentos/arquivo.pdf"

    s3.put_object(
        Bucket=bucket,
        Key=chave,
        Body=b"Conteudo privado",
    )

    repositorio = S3StorageRepository(
        s3_client=s3,
        bucket_name=bucket,
    )

    # Act
    url = repositorio.generate_presigned_url(
        key=chave,
        expiration=300,
    )

    # Assert
    assert isinstance(url, str)
    assert url.startswith("https://")
    assert "X-Amz-Signature" in url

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


def test_deve_criar_cliente_s3_com_regiao_configurada():
    cliente = criar_cliente_s3()

    assert cliente.meta.service_model.service_name == "s3"
    assert cliente.meta.region_name == "us-east-2"
