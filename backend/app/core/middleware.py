# backend/app/core/middleware.py

import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.core.logging import logger


class LoggingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next) -> Response:

        # 1. Kirish vaqtini belgilash
        start_time = time.perf_counter()

        # 2. So'rov ma'lumotlari
        method = request.method
        url    = request.url.path
        ip     = request.client.host if request.client else "unknown"

        # 3. So'rovni davom ettirish
        try:
            response = await call_next(request)
        except Exception as e:
            logger.critical(
                f"Kutilmagan xato: "
                f"method={method} "
                f"url={url} "
                f"ip={ip} "
                f"error={str(e)}"
            )
            raise

        # 4. Vaqtni hisoblash
        duration_ms = round((time.perf_counter() - start_time) * 1000)

        # 5. Status kodga qarab log darajasi
        status_code = response.status_code

        log_message = (
            f"method={method} "
            f"url={url} "
            f"status={status_code} "
            f"duration={duration_ms}ms "
            f"ip={ip}"
        )

        if status_code >= 500:
            logger.error(log_message)
        elif status_code >= 400:
            logger.warning(log_message)
        else:
            logger.info(log_message)

        return response