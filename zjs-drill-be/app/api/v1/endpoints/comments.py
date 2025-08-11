# app/api/v1/endpoints/comments.py
from typing import Any
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlmodel import Session

from app.api import deps
# 确保导入路径正确
from app.crud.crud_comment import crud_comment
from app.crud.crud_like import crud_like  # 假设我们仍然需要它来计算点赞数
from app.schemas.comment import CommentCreate, CommentInDB, CommentUpdate, CommentPage, HotComment
from app.schemas.common import Response
from app.utils.custom_log import logger
from typing import Any, List # 导入 List

router = APIRouter()


@router.post("/", response_model=Response[CommentInDB], status_code=status.HTTP_201_CREATED)
def create_comment(
        *,
        db: Session = Depends(deps.get_db),
        comment_in: CommentCreate
) -> Any:
    """
    (公共接口) 创建一条新评论。
    - `game_id` 和 `comment` 是必需的。
    - `parent_id` 默认为 0，表示顶级评论。
    """
    comment = crud_comment.create(db, obj_in=comment_in)
    logger.info(f"Created new comment with ID {comment.id} for game_id {comment.game_id}.")
    # 返回的 comment 实例会被 CommentInDB schema 自动验证和格式化
    return Response(data=comment)


@router.get("/", response_model=Response[CommentPage])
def read_comments(
        *,
        db: Session = Depends(deps.get_db),
        task_id: str = Query(None, description="按任务ID筛选"),
        game_id: str = Query(None, description="按游戏角色ID筛选"),
        camp: str = Query(None, description="按阵营筛选"),
        parent_id: int = Query(None, description="按父评论ID筛选 (0=顶级评论)"),
        skip: int = Query(0, ge=0, description="分页起始位置"),
        limit: int = Query(100, ge=1, le=200, description="每页数量")
) -> Any:
    """
    (公共接口) 多条件分页查询评论列表。
    返回结果包含当前页的评论列表 `items` 和符合条件的总记录数 `total`。
    """
    comments, total = crud_comment.get_multi_with_filters(
        db,
        task_id=task_id,
        game_id=game_id,
        camp=camp,
        parent_id=parent_id,
        skip=skip,
        limit=limit
    )

    # 动态计算点赞数并组装返回数据
    items_with_likes = []
    for comment in comments:
        comment_data = CommentInDB.model_validate(comment)
        # 假设 crud_like 存在且可用
        try:
            comment_data.like_count = crud_like.count_by_comment_id(db, comment_id=comment.id)
        except Exception:
            # 如果点赞表或功能不存在，则默认为0
            comment_data.like_count = 0
        items_with_likes.append(comment_data)

    page_data = CommentPage(items=items_with_likes, total=total)
    return Response(data=page_data)


@router.put("/{comment_id}", response_model=Response[CommentInDB])
def update_comment(
        *,
        db: Session = Depends(deps.get_db),
        comment_id: int,
        comment_in: CommentUpdate
) -> Any:
    """
    (公共接口) 修改一条评论的内容或有效性。
    """
    db_comment = crud_comment.get(db, id=comment_id)
    if not db_comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")

    updated_comment = crud_comment.update(db, db_obj=db_comment, obj_in=comment_in)
    logger.info(f"Updated comment with ID {comment_id}.")
    return Response(data=updated_comment)


@router.delete("/{comment_id}", response_model=Response)
def delete_comment(
        *,
        db: Session = Depends(deps.get_db),
        comment_id: int
) -> Any:
    """
    (公共接口) 删除一条评论。
    警告：此操作会直接删除记录，其子评论将变为孤立状态。
    """
    db_comment = crud_comment.get(db, id=comment_id)
    if not db_comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")

    crud_comment.remove(db, id=comment_id)
    logger.info(f"Deleted comment with ID {comment_id}.")
    return Response(msg=f"Comment with ID {comment_id} deleted successfully.")

# --- 这里是新增的热评接口 ---
@router.get("/hot", response_model=Response[List[HotComment]])
def read_hot_comments(
    *,
    db: Session = Depends(deps.get_db),
    hot_threshold: int = Query(10, ge=1, description="定义热评的阈值 (点赞数+回复数)"),
    limit: int = Query(10, ge=1, le=50, description="返回的热评数量")
) -> Any:
    """
    (公共接口) 获取热评列表。
    热度 = 点赞数 + 回复数。
    默认查询热度 >= 10 的前 10 条顶级评论。
    """
    hot_comments_data = crud_comment.get_hot_comments(
        db, hot_threshold=hot_threshold, limit=limit
    )

    # 将查询结果组装成 HotComment schema 列表
    results = []
    for comment, total_likes, total_replies in hot_comments_data:
        # 使用 model_validate 从 ORM 对象创建 Pydantic 实例
        hot_comment_obj = HotComment.model_validate(comment)
        # 手动填充聚合计算出的字段
        hot_comment_obj.like_count = total_likes
        hot_comment_obj.reply_count = total_replies
        results.append(hot_comment_obj)

    return Response(data=results)