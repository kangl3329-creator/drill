# app/services/api_clients.py (最终修正版)
import httpx
from typing import List, Dict, Optional
from app.utils.custom_log import logger
from app.schemas.comment import CommentInDB
from app.core.config import settings # ✨ 1. 导入 settings 对象

async def get_scores_from_third_party(comment: CommentInDB) -> Optional[Dict]:
    """
    异步调用第三方打分API。
    使用 AsyncHTTPTransport 并设置 proxy=None 来明确禁用任何系统代理。
    """
    payload = {
        "id": comment.id,
        "comment": comment.comment,
        "game_id": comment.game_id,     # <-- Added
        "parent_id": comment.parent_id, # <-- Added
        "task_id": comment.task_id,     # <-- Added
        "camp": comment.camp,            # <-- Added
        "create_at": comment.create_at.strftime('%Y-%m-%d %H:%M:%S')  # <-- Added
    }

    # --- 这是最关键的修改 ---
    # 为异步客户端配置异步的传输器 AsyncHTTPTransport
    mounts = {
        "http://": httpx.AsyncHTTPTransport(proxy=None),
        "https://": httpx.AsyncHTTPTransport(proxy=None),
    }

    try:
        # 在 AsyncClient 中传入 mounts 参数
        async with httpx.AsyncClient(timeout=10.0, mounts=mounts) as client:
            logger.info(f"Calling scoring API directly for comment {comment.id}...")
            response = await client.post(settings.SCORING_API_URL, json=payload)

            # 检查非2xx的HTTP状态码
            response.raise_for_status()

            # result 现在是一个字典，形如 {"effective": 1, "scores": [...]}
            result = response.json()
            logger.info(f"Received result from API for comment {comment.id}: {result}")
            return result # 直接返回这个字典

    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP Status Error after disabling proxy: {e.response.status_code} - Response: {e.response.text}")
        logger.exception("Full exception details:")
        return None
    except httpx.RequestError as e:
        logger.error(f"HTTP Request Error after disabling proxy (e.g., connection refused): {e}")
        logger.exception("Full exception details:")
        return None
    except Exception as e:
        logger.exception(f"An unexpected error occurred in get_scores_from_third_party for comment {comment.id}")
        return None