from app.lambda_handlers.health_check import lambda_handler


def test_deve_retornar_status_healthy():
    resultado = lambda_handler({}, None)

    assert resultado["status"] == "healthy"
    assert resultado["service"] == "projeto90d"
    assert resultado["message"] == "Lambda executada com sucesso."


def test_deve_registrar_logs_ao_executar_health_check(caplog):
    with caplog.at_level("INFO"):
        lambda_handler({}, None)

    assert "Iniciando execução do health check" in caplog.text
    assert "Health check concluído com sucesso" in caplog.text
