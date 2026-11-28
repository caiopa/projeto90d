import re


def mascarar_cpf(cpf: str) -> str:
    numeros = re.sub(r"\D", "", cpf)

    if len(numeros) != 11:
        raise ValueError("O CPF deve conter 11 dígitos.")

    return f"***.***.***-{numeros[-2:]}"
