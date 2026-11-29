import boto3

import pytest
from moto import mock_aws

from app.core.exceptions import AppException
from app.repositories.parameter_store_repository import ParameterStoreRepository


@mock_aws
def test_deve_ler_parametro_seguro_do_parameter_store():
    # Arrange
    ssm = boto3.client("ssm", region_name="us-east-2")

    nome = "/projeto90d/database/password"
    valor = "senha-super-secreta"

    ssm.put_parameter(
        Name=nome,
        Value=valor,
        Type="SecureString",
    )

    repositorio = ParameterStoreRepository(ssm_client=ssm)

    # Act
    resultado = repositorio.get_secure_parameter(name=nome)

    # Assert
    assert resultado == valor


@mock_aws
def test_deve_retornar_erro_quando_parametro_nao_existir():
    # Arrange
    ssm = boto3.client("ssm", region_name="us-east-2")

    repositorio = ParameterStoreRepository(ssm_client=ssm)

    # Act / Assert
    with pytest.raises(AppException) as erro:
        repositorio.get_secure_parameter(name="/projeto90d/database/nao-existe")

    assert erro.value.code == "PARAMETER_NOT_FOUND"
    assert erro.value.status_code == 404
