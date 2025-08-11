# app/api/v1/endpoints/cases.py (简化版)
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query # 导入 Query
from sqlmodel import Session

from app.api import deps
from app.crud.crud_case import crud_case
from app.models.models import SysUser, Case
from app.schemas.case import CaseCreate, CaseUpdate, CaseInDB
from app.schemas.common import Response
from app.utils.custom_log import logger
from app.schemas.pagination import Page # ✨ 导入我们新的分页 Schema

router = APIRouter()


@router.post("/", response_model=Response[CaseInDB], status_code=status.HTTP_201_CREATED)
def create_case(
        *,
        db: Session = Depends(deps.get_db),
        case_in: CaseCreate,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    (受保护) 创建一个新案例。
    """
    # 由于 schema 和 model 的 image_url 类型一致，可以直接使用基类的方法
    # 不再需要手动转换
    db_obj = crud_case.create(db=db, obj_in=case_in)

    # 手动设置创建者
    db_obj.create_by = current_user.username
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)

    logger.info(f"User '{current_user.username}' created case '{db_obj.title}'.")
    return Response(data=db_obj)


@router.put("/{case_id}", response_model=Response[CaseInDB])
def update_case(
        *,
        db: Session = Depends(deps.get_db),
        case_id: int,
        case_in: CaseUpdate,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    (受保护) 更新一个案例。
    """
    case = crud_case.get(db, id=case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")

    # 也不再需要对 image_url 进行特殊处理，直接调用基类 update 即可
    updated_case = crud_case.update(db, db_obj=case, obj_in=case_in)

    logger.info(f"User '{current_user.username}' updated case ID {case_id}.")
    return Response(data=updated_case)


# ... read_cases, read_case, delete_case 函数不需要任何改动 ...
@router.get("/", response_model=Response[List[CaseInDB]])
def read_cases(
        db: Session = Depends(deps.get_db),
        skip: int = 0,
        limit: int = 100,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    cases = crud_case.get_multi(db, skip=skip, limit=limit)
    return Response(data=cases)


# ✨ 修改 read_cases 接口
@router.get("/page", response_model=Response[Page[CaseInDB]])
def read_cases(
        db: Session = Depends(deps.get_db),
        page: int = Query(1, ge=1, description="页码"),
        size: int = Query(10, ge=1, le=100, description="每页数量"),
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    """
    (受保护) 获取案例列表，支持分页。
    """
    # 调用新的 CRUD 方法
    cases, total = crud_case.get_multi_paginated(db=db, page=page, size=size)

    # 构建分页响应数据
    page_data = Page(items=cases, total=total, page=page, size=size)

    return Response(data=page_data)

@router.get("/{case_id}", response_model=Response[CaseInDB])
def read_case(
        *,
        db: Session = Depends(deps.get_db),
        case_id: int,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    case = crud_case.get(db, id=case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    return Response(data=case)


@router.delete("/{case_id}", response_model=Response)
def delete_case(
        *,
        db: Session = Depends(deps.get_db),
        case_id: int,
        current_user: SysUser = Depends(deps.get_current_user)
) -> Any:
    case = crud_case.get(db, id=case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    crud_case.remove(db, id=case_id)
    logger.info(f"User '{current_user.username}' deleted case ID {case_id}.")
    return Response(msg=f"Case with ID {case_id} deleted successfully.")