import json
import logging
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
        }

        campos_extras = [
            "request_id",
            "method",
            "path",
            "status_code",
        ]

        for campo in campos_extras:
            valor = getattr(record, campo, None)

            if valor is not None:
                log_data[campo] = valor

        # Inclui os detalhes da exceção, quando existirem
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, ensure_ascii=False)


def configurar_logging():
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())

    logging.basicConfig(
        level=logging.INFO,
        handlers=[handler],
        force=True,
    )
