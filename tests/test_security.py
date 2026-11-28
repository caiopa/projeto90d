import pytest

from app.core.security import mascarar_cpf


def test_mascarar_cpf_com_pontuacao():
    resultado = mascarar_cpf("123.456.789-09")

    assert resultado == "***.***.***-09"


def test_mascarar_cpf_sem_pontuacao():
    resultado = mascarar_cpf("12345678909")

    assert resultado == "***.***.***-09"


def test_mascarar_cpf_com_quantidade_invalida():
    with pytest.raises(
        ValueError,
        match="O CPF deve conter 11 dígitos.",
    ):
        mascarar_cpf("123456789")
