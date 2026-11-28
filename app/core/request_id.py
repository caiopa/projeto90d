import logging
from uuid import UUID, uuid4

from fastapi import FastAPI, Request

logger = logging.getLogger(__name__)


def registrar_middleware_request_id(app: FastAPI) -> None:

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):

        request_id_recebido = request.headers.get("X-Request-ID")

        try:
            if request_id_recebido:
                request_id = str(UUID(request_id_recebido))
            else:
                request_id = str(uuid4())

        except ValueError:
            request_id = str(uuid4())

        request.state.request_id = request_id

        response = await call_next(request)

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Requisicao HTTP processada",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
            },
        )

        return response
