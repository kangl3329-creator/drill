# app/api/v1/endpoints/tasks.py
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query # 导入 Query
from sqlmodel import Session
from datetime import datetime

from app.api import deps
from app.crud.crud_task import crud_task
from app.crud.crud_case import crud_case # 1. 导入 crud_case
from app.models.models import SysUser, Task
from app.schemas.task import TaskCreate, TaskUpdate, TaskInDB
from app.schemas.common import Response
from app.utils.custom_log import logger
from app.schemas.pagination import Page # ✨ 导入我们新的分页 Schema

router = APIRouter()


@router.post("/", response_model=Response[TaskInDB], status_code=status.HTTP_201_CREATED)
def create_task(
        *,
        db: Session = Depends(deps.get_db),
        task_in: TaskCreate,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    创建一个新的演练任务。
    task_no 和 task_name 由后端根据规则自动生成。
    必须提供有效的 case_id。
    """
    logger.info(f"User '{current_user.username}' is creating a new task from case_id '{task_in.case_id}'.")

    # 2. 根据 case_id 查询案例信息
    case = crud_case.get(db, id=int(task_in.case_id))
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Case with id {task_in.case_id} not found."
        )

    # 3. 准备用于生成字段的时间戳
    now = datetime.now()
    time_str_for_no = now.strftime('%Y%m%d%H%M%S')
    time_str_for_name = now.strftime('%Y%m%d%H%M%S')  # 或者用不同的格式，这里保持一致

    # 4. 生成 task_no 和 task_name
    task_no = f"T{time_str_for_no}"
    task_name = f"{case.title}_{current_user.username}_{time_str_for_name}"

    # 5. 准备要存入数据库的数据
    task_data = task_in.model_dump()

    task_data['task_no'] = task_no
    task_data['task_name'] = task_name
    task_data['create_by'] = current_user.username

    # 6. 使用 ORM 模型创建实例并存入数据库
    db_task = Task(**task_data)

    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    logger.info(f"Successfully created task '{db_task.task_name}' with no '{db_task.task_no}'.")
    return Response(data=db_task)


@router.get("/", response_model=Response[List[TaskInDB]])
def read_tasks(
        db: Session = Depends(deps.get_db),
        skip: int = 0,
        limit: int = 100,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    获取演练任务列表。需要登录。
    """
    tasks = crud_task.get_multi(db, skip=skip, limit=limit)
    return Response(data=tasks)


# 3. 修改 read_tasks 路由
@router.get("/page", response_model=Response[Page[TaskInDB]])
def read_tasks(
        db: Session = Depends(deps.get_db),
        page: int = Query(1, ge=1, description="页码"),
        size: int = Query(10, ge=1, le=100, description="每页数量"),
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    (受保护) 获取演练任务列表，支持分页。
    """
    # 4. 调用通用的分页 CRUD 方法
    tasks, total = crud_task.get_multi_paginated(db=db, page=page, size=size)

    # 5. 构建分页响应数据
    page_data = Page(items=tasks, total=total, page=page, size=size)

    return Response(data=page_data)

@router.get("/{task_id}", response_model=Response[TaskInDB])
def read_task_by_id(
        task_id: int,
        db: Session = Depends(deps.get_db),
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    根据ID获取单个任务信息。需要登录。
    """
    task = crud_task.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(data=task)


@router.put("/{task_id}", response_model=Response[TaskInDB])
def update_task(
        *,
        db: Session = Depends(deps.get_db),
        task_id: int,
        task_in: TaskUpdate,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    更新一个任务。需要登录。
    """
    task = crud_task.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    logger.info(f"User '{current_user.username}' is updating task ID {task_id}.")
    updated_task = crud_task.update(db, db_obj=task, obj_in=task_in)
    return Response(data=updated_task)


@router.delete("/{task_id}", response_model=Response)
def delete_task(
        *,
        db: Session = Depends(deps.get_db),
        task_id: int,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    删除一个任务。需要登录。
    """
    task = crud_task.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    logger.info(f"User '{current_user.username}' is deleting task ID {task_id}.")
    crud_task.remove(db, id=task_id)
    return Response(msg=f"Task with ID {task_id} deleted successfully.")