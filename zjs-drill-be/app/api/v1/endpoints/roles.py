# app/api/v1/endpoints/roles.py
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.api import deps
from app.crud.crud_role import crud_role
from app.models.models import SysRole, SysUser
from app.schemas.role import RoleCreate, RoleUpdate, RoleInDB
from app.schemas.common import Response
from app.utils.custom_log import logger

router = APIRouter()


@router.post("/", response_model=Response[RoleInDB], status_code=status.HTTP_201_CREATED)
def create_role(
        *,
        db: Session = Depends(deps.get_db),
        role_in: RoleCreate,
        current_user: SysUser = Depends(deps.get_current_user)
):
    """
    创建新角色。
    """
    # 补充创建者信息
    db_role = SysRole.model_validate(role_in)
    db_role.create_by = current_user.username

    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    logger.info(f"User '{current_user.username}' created role '{db_role.role_code}'.")
    return Response(data=db_role)


@router.get("/", response_model=Response[List[RoleInDB]])
def read_roles(
        db: Session = Depends(deps.get_db),
        skip: int = 0,
        limit: int = 100,
        current_user: SysUser = Depends(deps.get_current_user)
):
    """
    获取角色列表。
    """
    roles = crud_role.get_multi(db, skip=skip, limit=limit)
    return Response(data=roles)


@router.get("/{role_id}", response_model=Response[RoleInDB])
def read_role_by_id(
        role_id: int,
        db: Session = Depends(deps.get_db),
        current_user: SysUser = Depends(deps.get_current_user)
):
    """
    根据ID获取单个角色信息。
    """
    role = crud_role.get(db, id=role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return Response(data=role)


@router.put("/{role_id}", response_model=Response[RoleInDB])
def update_role(
        *,
        db: Session = Depends(deps.get_db),
        role_id: int,
        role_in: RoleUpdate,
        current_user: SysUser = Depends(deps.get_current_user)
):
    """
    更新角色信息。
    """
    role = crud_role.get(db, id=role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    updated_role = crud_role.update(db, db_obj=role, obj_in=role_in)
    logger.info(f"User '{current_user.username}' updated role ID {role_id}.")
    return Response(data=updated_role)


@router.delete("/{role_id}", response_model=Response)
def delete_role(
        *,
        db: Session = Depends(deps.get_db),
        role_id: int,
        current_user: SysUser = Depends(deps.get_current_user)
):
    """
    删除角色。
    """
    role = crud_role.get(db, id=role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    crud_role.remove(db, id=role_id)
    logger.info(f"User '{current_user.username}' deleted role ID {role_id}.")
    return Response(msg=f"Role with ID {role_id} deleted successfully.")