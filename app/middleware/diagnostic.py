from time import perf_counter
from typing import Callable

from fastapi import Request, Response

from cores.logger.logging import ApiLogger


async def diagnostic_logging_middleware(request: Request, call_next: Callable) -> Response:
    """Middleware ghi log chẩn đoán cho mỗi request.

    - Ghi nhận method, path, user_id (nếu có)
    - Đo thời gian xử lý và status code
    """
    start = perf_counter()
    user_id = None
    try:
        # Lấy user từ state (đã được auth middleware gán) nếu có
        requester = getattr(request.state, "requester", None)
        user_id = getattr(requester, "user_id", None)
    except Exception:
        pass

    response: Response
    try:
        response = await call_next(request)
        return response
    finally:
        elapsed_ms = (perf_counter() - start) * 1000.0
        try:
            status = response.status_code if 'response' in locals() else 'N/A'
        except Exception:
            status = 'N/A'

        # Nếu status là lỗi, ghi log error để dễ phát hiện
        try:
            if isinstance(status, int) and status >= 500:
                ApiLogger.error(
                    f"[HTTP-ERROR] {request.method} {request.url.path} status={status}",
                    f"user_id={user_id}",
                )
        except Exception:
            pass

