# app/middleware/logging_middleware.py
import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.concurrency import iterate_in_threadpool
import json

from app.utils.custom_log import logger  # 导入我们自定义的 logger


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
            self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # --- 1. 记录请求信息 ---
        start_time = time.time()

        # 为了能重复读取 request body，需要特殊处理
        req_body = await request.body()

        log_str = (
            f"\n-------------------- Request Log --------------------\n"
            f"| Path: {request.method} {request.url.path}\n"
            f"| Client: {request.client.host}:{request.client.port}\n"
            f"| Headers: {dict(request.headers)}\n"
        )

        # 尝试将请求体解码为 JSON 格式，如果失败则直接显示字节
        try:
            # 对于 application/json 类型，解码为 dict
            if "application/json" in request.headers.get("content-type", ""):
                log_str += f"| Body: {json.loads(req_body.decode('utf-8'))}\n"
            # 如果是表单数据，可以进一步处理，这里简化为字节
            else:
                log_str += f"| Body (Bytes): {req_body}\n"

        except Exception:
            log_str += f"| Body (Bytes): {req_body}\n"

        # --- 2. 处理请求并获取响应 ---
        response = await call_next(request)

        # --- 3. 记录响应信息 ---
        process_time = time.time() - start_time

        # 为了能重复读取 response body，同样需要特殊处理
        res_body = b""
        async for chunk in response.body_iterator:
            res_body += chunk

        log_str += (
            f"-------------------- Response Log -------------------\n"
            f"| Status Code: {response.status_code}\n"
            f"| Process Time: {process_time:.4f}s\n"
        )

        # 尝试解码响应体
        try:
            log_str += f"| Response Body: {json.loads(res_body.decode('utf-8'))}\n"
        except Exception:
            log_str += f"| Response Body (Bytes): {res_body}\n"

        log_str += "------------------------------------------------------"

        logger.info(log_str)

        # 因为我们已经消耗了原始的 response.body_iterator，
        # 所以需要返回一个新的 Response 对象，其中包含我们捕获的响应体。
        return Response(
            content=res_body,
            status_code=response.status_code,
            headers=dict(response.headers),
            media_type=response.media_type,
        )