import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    logger.info("Iniciando execução do health check")

    resultado = {
        "status": "healthy",
        "service": "projeto90d",
        "message": "Lambda executada com sucesso.",
    }

    logger.info("Health check concluído com sucesso")

    return resultado
