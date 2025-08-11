# app/services/drill_service.py
import asyncio
from typing import List, Dict
from fastapi.concurrency import run_in_threadpool
from app.utils.custom_log import logger
from app.db.session import SessionLocal
from app.crud.crud_comment import crud_comment
from app.crud.crud_like import crud_like
from app.crud.crud_task import crud_task
from app.crud.crud_score import crud_score # 2. 导入 crud_score
from app.models.models import Score
from app.schemas.comment import CommentCreate, CommentInDB
from app.schemas.like import LikeCreate, LikeInDB as LikeInDBSchema
from app.schemas.score import ScoreCreate, ScoreInDB
from .ws_manager import ws_manager
from .api_clients import get_scores_from_third_party
from pydantic import ValidationError # <--- Make sure to import ValidationError

# 队列1: 用于接收来自WebSocket的原始消息（评论、点赞等），支持高并发写入。
message_queue = asyncio.Queue()
# 队列2: 用于存放待打分的评论，确保对第三方API的调用是串行的、一个接一个的。
scoring_queue = asyncio.Queue()

# 全局字典，用于缓存每个任务的内存状态，以高效地检测状态变化。
task_states: Dict[int, int] = {}


# --- 同步数据库操作函数 (设计为在线程池中运行) ---
def process_comment_in_db(message_data: dict, connection):
    """处理评论消息的同步数据库逻辑，并返回安全的Pydantic模型。"""
    try:
        with SessionLocal() as db:
            # --- Let's add more logging to see the data before conversion ---
            logger.debug(f"Raw connection data: game_id='{connection.game_id}' (type: {type(connection.game_id)}), "
                         f"task_id='{connection.task_id}' (type: {type(connection.task_id)})")

            comment_data_for_creation = {
                "comment": message_data.get("message"),
                "parent_id": message_data.get("parent_id", 0)
            }

            try:
                comment_data_for_creation['game_id'] = int(connection.game_id)
                comment_data_for_creation['task_id'] = int(connection.task_id)
                comment_data_for_creation['camp'] = connection.camp
            except (ValueError, TypeError) as e:
                logger.error(f"Could not convert IDs to integers. Error: {e}")
                return None, None

            logger.debug(f"Data prepared for Pydantic validation: {comment_data_for_creation}")

            # --- CORE DEBUGGING STEP: Catch the specific error ---
            try:
                comment_in = CommentCreate(**comment_data_for_creation)
            except ValidationError as e:
                # This will print the full, detailed list of validation errors
                logger.error("Pydantic ValidationError occurred!")
                logger.error(f"Validation failed for data: {comment_data_for_creation}")
                logger.error(f"Detailed Pydantic errors:\n{e.json()}")  # Use e.json() for a structured output
                return None, None
            # ----------------------------------------------------

            new_comment_orm = crud_comment.create(db, obj_in=comment_in)
            # ... (rest of the function)
            like_count = crud_like.count_by_comment_id(db, comment_id=new_comment_orm.id)
            comment_out = CommentInDB.model_validate(new_comment_orm)
            comment_out.nick_name = connection.nick_name
            comment_out.like_count = like_count
            broadcast_data = {"type": "comment", "message": comment_out.model_dump(mode='json')}
            return comment_out, broadcast_data

    except Exception:
        logger.exception("A top-level error occurred in process_comment_in_db")
        return None, None


def check_task_states_in_db() -> List[tuple[int, int]]:
    try:
        with SessionLocal() as db:
            active_task_ids = {conn.task_id for conn in ws_manager.active_connections.values()}
            if not active_task_ids: return []
            tasks_to_broadcast = []
            for task_id in active_task_ids:
                task = crud_task.get(db, id=task_id)
                if task and task.task_state != task_states.get(task_id):
                    tasks_to_broadcast.append((task_id, task.task_state))
            return tasks_to_broadcast
    except Exception:
        logger.exception("Error checking task states in DB")
        return []


# --- 异步后台任务 ---
async def score_comment_task(comment: CommentInDB):
    """
    异步任务：调用API为评论打分，更新评论的effective状态，并保存分数。
    """
    try:
        if not all([comment.id, comment.task_id, comment.camp, comment.nick_name]):
            logger.error(f"Incomplete comment object passed to score_comment_task. Comment: {comment.model_dump()}")
            return

        logger.info(f"Starting scoring for comment_id: {comment.id}")
        # 1. 调用API，api_result 是一个字典: {"effective": 1, "scores": [...]}
        api_result = await get_scores_from_third_party(comment)
        if not api_result:
            logger.warning(f"Did not receive a valid result from API for comment {comment.id}.")
            return

        # 2. 从结果中提取 effective 状态和 scores 列表
        effective_status = api_result.get('effective')
        scores_data = api_result.get('scores', [])  # 如果'scores'不存在，给一个空列表

        # 定义一个在线程池中运行的同步函数来处理所有数据库操作
        def update_db_in_thread() -> List[ScoreInDB]:
            with SessionLocal() as db:
                # 3. 更新评论的 effective 字段
                if effective_status is not None:
                    db_comment = crud_comment.get(db, id=comment.id)
                    if db_comment:
                        db_comment.effective = effective_status
                        db.add(db_comment)
                        # 我们将在最后统一 commit
                        logger.info(f"Updating comment {comment.id} effective status to {effective_status}.")
                    else:
                        logger.warning(f"Comment {comment.id} not found in DB for effective status update.")

                # 4. 保存分数列表 (逻辑与之前类似)
                saved_schemas = []
                if scores_data:
                    for score_item in scores_data:
                        try:
                            score_in = ScoreCreate(**score_item)
                            orm_obj = crud_score.upsert(db, obj_in=score_in)
                            saved_schemas.append(ScoreInDB.model_validate(orm_obj))
                        except ValidationError as e:
                            logger.error(f"Pydantic validation failed for score item: {score_item}. Error: {e}")
                            continue  # 跳过无效的分数项

                db.commit()  # 一次性提交所有更改
                return saved_schemas

        # 5. 在线程池中执行数据库更新操作
        saved_score_schemas = await run_in_threadpool(update_db_in_thread)

        # 6. 如果有分数被保存，则广播更新
        if saved_score_schemas:
            message = {
                "type": "scores_updated",
                "message": {
                    "comment_id": comment.id,
                    "scores": [s.model_dump(mode='json') for s in saved_score_schemas],
                    "camp": comment.camp,
                    "nick_name": comment.nick_name,
                    # 可以选择性地将 effective 状态也包含在广播消息中
                    "effective": effective_status
                }
            }
            await ws_manager.broadcast_to_task(int(comment.task_id), message)
            logger.info(f"Broadcasted score updates for comment_id: {comment.id}")

    except Exception:
        logger.exception(f"Error in score_comment_task for comment_id {comment.id}")

# --- 后台工作者 (Workers) ---
async def process_message_queue():
    """工作者1: 处理来自WebSocket的实时消息。"""
    logger.info("Message queue processor started.")
    while True:
        try:
            message_data, connection = await message_queue.get()
            if message_data.get("type") == "comment":
                comment_out, broadcast_data = await run_in_threadpool(process_comment_in_db, message_data, connection)
                if comment_out and broadcast_data:
                    await ws_manager.broadcast_to_task(connection.task_id, broadcast_data)
                    await scoring_queue.put(comment_out)
            # 可以扩展 elif 来处理 'like' 等其他消息类型
        except asyncio.CancelledError:
            logger.info("Message queue processor is shutting down.");
            break
        except Exception:
            logger.exception("Error processing message from queue")
        finally:
            if not message_queue.empty(): message_queue.task_done()


async def process_scoring_queue():
    """工作者2: 串行处理打分任务，避免冲击外部API。"""
    logger.info("Sequential scoring queue processor started.")
    while True:
        try:
            comment_to_score = await scoring_queue.get()
            await score_comment_task(comment_to_score)
        except asyncio.CancelledError:
            logger.info("Scoring queue processor is shutting down.");
            break
        except Exception:
            logger.exception("Error processing message from scoring queue")
        finally:
            if not scoring_queue.empty(): scoring_queue.task_done()


async def monitor_task_states():
    """工作者3: 定期监控数据库中的任务状态，并广播系统级通知。"""
    logger.info("Task state monitor started.")
    while True:
        try:
            tasks_to_broadcast = await run_in_threadpool(check_task_states_in_db)
            for task_id, new_state in tasks_to_broadcast:
                logger.info(f"Task {task_id} state changed to {new_state}.")
                if new_state == 2:
                    await ws_manager.broadcast_to_task(task_id, {"type": "system", "message": "start"})
                elif new_state == 3:
                    await ws_manager.broadcast_to_task(task_id, {"type": "system", "message": "end"})
                    conns_to_close = [c for c in ws_manager.active_connections.values() if c.task_id == task_id]
                    await asyncio.gather(*[c.websocket.close(code=1000) for c in conns_to_close],
                                         return_exceptions=True)
                elif new_state == 4:
                    await ws_manager.broadcast_to_task(task_id, {"type": "system", "message": "pause"})
                task_states[task_id] = new_state
        except asyncio.CancelledError:
            logger.info("Task state monitor is shutting down.");
            break
        except Exception:
            logger.exception("Error in task state monitor")
        await asyncio.sleep(5)


# --- 后台任务生命周期管理 ---
background_tasks = set()


def start_background_tasks():
    logger.info("Starting all background services...")
    tasks = [
        asyncio.create_task(process_message_queue()),
        asyncio.create_task(process_scoring_queue()),
        asyncio.create_task(monitor_task_states())
    ]
    for task in tasks:
        background_tasks.add(task)
        task.add_done_callback(background_tasks.discard)


def stop_background_tasks():
    logger.info("Stopping all background services...")
    for task in background_tasks: task.cancel()