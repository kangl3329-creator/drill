# app/api/v1/endpoints/public.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.api import deps
from app.crud.crud_student import crud_student
from app.schemas.common import Response
from app.schemas.student import StudentLogin, StudentInDB # 1. 导入新的 Schema
from app.utils.custom_log import logger
from app.crud.crud_case import crud_case
from app.schemas.case import CaseInDB
import random

from typing import List, Any
from app.crud.crud_task import crud_task
from app.schemas.task import TaskInDB
from app.crud.crud_game import crud_game
from app.schemas.game import GameCreate, GameUpdate, GameInDB
router = APIRouter()

# --- 新增学员登录接口 ---
@router.post("/student/auth", response_model=Response[StudentInDB], tags=["Public"])
def authenticate_or_create_student(
        *,
        db: Session = Depends(deps.get_db),
        student_in: StudentLogin
):
    """
    学员登录或自动注册。
    根据用户名查询，如果学员存在则返回其信息；
    如果不存在，则使用提供的用户名和手机号自动创建新学员并返回信息。
    """
    logger.info(f"Authenticating or creating student: {student_in.user_name}")
    student = crud_student.get_or_create(db, student_in=student_in)
    logger.info(f"Student '{student.user_name}' processed successfully (found or created).")
    return Response(data=student)

# --- 查询案例 ---
@router.get("/cases/{case_id}", response_model=Response[CaseInDB], tags=["Public"])
def read_case(
        *,
        db: Session = Depends(deps.get_db),
        case_id: int,
) -> Any:
    """
    根据case_id查询单个案例。
    """
    case = crud_case.get(db, id=case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    return Response(data=case)

# --- 查询任务 ---
@router.get("/tasks/{task_no}", response_model=Response[TaskInDB], tags=["Public"])
def read_task_by_id(
        task_no: str,
        db: Session = Depends(deps.get_db),
) -> Any:
    """
    根据task_no获取单个任务信息。
    """
    task = crud_task.get_by_field(db, field_name="task_no", field_value=task_no)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(data=task)




# --- 创建游戏角色 ---
ADJECTIVES = ["月亮解忧店", "星河没有星", "断送流年", "捡到一束光", "萌迹多端", "阑珊灯火", "南窗听雨", "枫叶轻飘", "梅香飘雪", "浮世三千", "醉已成风","雨后清凉","何以笙箫","放马南山","一袭雨尘","天外飞来客","灯下书海游","寂寞在此杯","夏暖心凉", "柠檬茶", "四月天", "梦在飞", "向阳", "万斯","苦夏","玫瑰湾","紫藤花","胖兔纸","萧寒","山菊","如溪","南山南","珊瑚梦","乘风"]

@router.post("/games/", response_model=Response[GameInDB], status_code=status.HTTP_200_OK, tags=["Public"])
def create_or_update_game(
        *,
        db: Session = Depends(deps.get_db),
        game_in: GameCreate,
) -> Any:
    """
    (公共接口) 创建或更新一个游戏记录。
    - 基于 (user_id, task_id) 组合键进行判断。
    - 如果记录已存在，则更新除 nick_name 之外的字段。
    - 如果记录不存在，则创建新记录，并可能自动生成 nick_name。
    """
    if not game_in.task_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="task_id is required for this operation."
        )
    existing_game = crud_game.get_by_user_and_task(
        db=db, user_id=game_in.user_id, task_id=game_in.task_id
    )
    if not existing_game:
        # 记录不存在，是创建流程
        if not game_in.nick_name:
            random_name = f"{game_in.camp.value + '-' }{random.choice(ADJECTIVES)}{random.randint(100, 999)}"
            game_in.nick_name = random_name
            logger.info(f"Record does not exist for {game_in.user_id}. Generated random name: {random_name}")

    # 调用 upsert 方法
    game = crud_game.upsert(db=db, obj_in=game_in)

    if existing_game:
        logger.info(f"Public endpoint updated game record for user_id '{game.user_id}' and task_id '{game.task_id}'.")
    else:
        logger.info(
            f"Public endpoint created game record for user_id '{game.user_id}' with nickname '{game.nick_name}'.")

    return Response(data=game)


# --- 获取游戏角色 ---
@router.get("/{user_id}/{task_id}", response_model=Response[GameInDB], tags=["Public"])
def read_game(
        *,
        db: Session = Depends(deps.get_db),
        user_id: str,
        task_id: str,
) -> Any:
    """
    根据user_id task_id获取单个游戏角色记录。
    """
    game = crud_game.get_by_user_and_task(db, user_id=user_id, task_id=task_id)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game record not found")
    return Response(data=game)

