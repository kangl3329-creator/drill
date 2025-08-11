# app/api/v1/endpoints/likes.py
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from sqlalchemy.exc import IntegrityError  # 用于捕获唯一键冲突

from app.api import deps
# 确保导入路径正确
from app.crud.crud_like import crud_like
from app.schemas.like import LikeCreate, LikeInDB
from app.schemas.common import Response
from app.utils.custom_log import logger
from pydantic import BaseModel

router = APIRouter()

class LikeCount(BaseModel):
    comment_id: int
    count: int


@router.post("/", response_model=Response[LikeInDB], status_code=status.HTTP_201_CREATED)
def like_a_comment(
        *,
        db: Session = Depends(deps.get_db),
        like_in: LikeCreate
) -> Any:
    """
    (公共接口) 点赞一条评论。
    在写入前会检查唯一性，如果用户已点赞，会返回 409 Conflict 错误。
    """
    # --- 新增的API层面预校验 ---
    existing_like = crud_like.get_by_comment_and_game(
        db, comment_id=like_in.comment_id, game_id=like_in.game_id
    )

    if existing_like:
        logger.warning(
            f"Attempted duplicate like (checked in API): game_id={like_in.game_id}, comment_id={like_in.comment_id}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The user has already liked this comment."
        )
    # --- 校验结束 ---

    # 如果校验通过，则创建点赞记录
    # 即使有API预校验，我们仍然保留 try...except 块，以应对高并发下的竞态条件，
    # 这是保证数据绝对正确的最后一道防线。
    try:
        like = crud_like.create(db, obj_in=like_in)
        logger.info(f"Game user {like.game_id} liked comment {like.comment_id}.")
        return Response(data=like)
    except IntegrityError:
        db.rollback()
        # 理论上，由于上面的预校验，代码很少会执行到这里，除非发生并发。
        # 但保留它是健壮的。
        logger.error(
            f"Duplicate like occurred despite API check (race condition): game_id={like_in.game_id}, comment_id={like_in.comment_id}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The user has already liked this comment (race condition)."
        )


@router.delete("/", response_model=Response)
def unlike_a_comment(
        *,
        db: Session = Depends(deps.get_db),
        like_in: LikeCreate  # 复用 LikeCreate schema 来接收取消点赞的请求
) -> Any:
    """
    (公共接口) 取消点赞。
    如果点赞记录不存在，会返回 404 Not Found 错误。
    """
    deleted_like = crud_like.remove_by_comment_and_game(
        db, comment_id=like_in.comment_id, game_id=like_in.game_id
    )

    if not deleted_like:
        logger.warning(f"Like not found for unlike attempt: game_id={like_in.game_id}, comment_id={like_in.comment_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Like record not found. Unable to unlike."
        )

    logger.info(f"Game user {like_in.game_id} unliked comment {like_in.comment_id}.")
    return Response(msg="Successfully unliked the comment.")


# --- 这里是新增的接口 ---
@router.get("/count/{comment_id}", response_model=Response[LikeCount])
def get_like_count_by_comment_id(
        *,
        db: Session = Depends(deps.get_db),
        comment_id: int
) -> Any:
    """
    (公共接口) 根据评论ID获取该评论的总点赞数。
    """
    # 直接调用 CRUD 层的方法
    count = crud_like.count_by_comment_id(db, comment_id=comment_id)

    # 包装成我们定义的 LikeCount schema
    count_data = LikeCount(comment_id=comment_id, count=count)

    return Response(data=count_data)