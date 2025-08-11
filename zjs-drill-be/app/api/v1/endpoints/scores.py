# app/api/v1/endpoints/scores.py
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query # 导入 Query
from sqlmodel import Session

from app.api import deps
from app.crud.crud_score import crud_score
from app.schemas.score import ScoreCreate, ScoreInDB
from app.schemas.common import Response
from app.utils.custom_log import logger
from pydantic import BaseModel

router = APIRouter()
# --- 新增一个用于返回总分的 Schema ---
class TotalScore(BaseModel):
    comment_id: int
    total_score: int
# --- 新增一个用于返回阵营分数的 Schema ---
class CampScore(BaseModel):
    camp: str
    total_score: int

@router.post("/", response_model=Response[ScoreInDB])
def create_or_update_score(
    *,
    db: Session = Depends(deps.get_db),
    score_in: ScoreCreate
) -> Any:
    """
    (公共接口) 为评论创建或更新一个维度的评分。
    - 基于 (comment_id, type, lable) 判断。
    - 如果已存在，则更新 score。
    - 如果不存在，则创建新记录。
    """
    score_obj = crud_score.upsert(db, obj_in=score_in)
    logger.info(f"Upserted score for comment {score_in.comment_id} on type '{score_in.type}' with lable '{score_in.lable}'.")
    return Response(data=score_obj)

@router.get("/{comment_id}", response_model=Response[List[ScoreInDB]])
def read_scores_by_comment(
    *,
    db: Session = Depends(deps.get_db),
    comment_id: int
) -> Any:
    """

    (公共接口) 获取指定评论的所有评分记录。
    """
    scores = crud_score.get_all_by_comment_id(db, comment_id=comment_id)
    if not scores:
        logger.warning(f"No scores found for comment_id: {comment_id}")
    return Response(data=scores)


# --- 这里是新增的接口 ---
@router.get("/total/{comment_id}", response_model=Response[TotalScore])
def get_total_score_for_comment(
        *,
        db: Session = Depends(deps.get_db),
        comment_id: int,
) -> Any:
    """
    (公共接口) 获取指定评论的总分。
    总分是该评论所有评分记录的 score 字段之和。
    """
    # 直接调用 CRUD 层的新方法
    total_score = crud_score.get_total_score_by_comment_id(db, comment_id=comment_id)

    # 包装成我们定义的 TotalScore schema
    score_data = TotalScore(comment_id=comment_id, total_score=total_score)

    return Response(data=score_data)


# --- 这里是新增的接口 ---
@router.get("/summary/by_camp", response_model=Response[List[CampScore]])
def get_scores_summary_by_camp(
        *,
        db: Session = Depends(deps.get_db),
        task_id: str = Query(None, description="可选，按特定任务ID进行统计")
) -> Any:
    """
    (公共接口) 按阵营统计所有评论的总分。
    可以按 task_id 进行筛选。
    """
    # 直接调用 CRUD 层的新方法
    camp_scores_data = crud_score.get_total_scores_by_camp(db, task_id=task_id)

    return Response(data=camp_scores_data)