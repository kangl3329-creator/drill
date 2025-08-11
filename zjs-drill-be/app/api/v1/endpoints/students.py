# app/api/v1/endpoints/students.py
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.api import deps
from app.crud.crud_student import crud_student
from app.models.models import SysUser
from app.schemas.student import StudentCreate, StudentUpdate, StudentInDB
from app.schemas.common import Response
from app.utils.custom_log import logger

router = APIRouter()


@router.post("/", response_model=Response[StudentInDB], status_code=status.HTTP_201_CREATED)
def create_student(
        *,
        db: Session = Depends(deps.get_db),
        student_in: StudentCreate,
        current_user: SysUser = Depends(deps.get_current_user)  # 需要管理员权限
) -> Any:
    """
    (管理员) 创建一个新学员。
    """
    logger.info(f"Admin '{current_user.username}' is creating student '{student_in.user_name}'.")
    existing_student = crud_student.get_by_username(db, user_name=student_in.user_name)
    if existing_student:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student with this username already exists."
        )

    student = crud_student.create(db, obj_in=student_in)
    return Response(data=student)


@router.get("/", response_model=Response[List[StudentInDB]])
def read_students(
        db: Session = Depends(deps.get_db),
        skip: int = 0,
        limit: int = 100,
        current_user: SysUser = Depends(deps.get_current_user)  # 需要管理员权限
) -> Any:
    """
    (管理员) 获取学员列表。
    """
    students = crud_student.get_multi(db, skip=skip, limit=limit)
    return Response(data=students)


@router.get("/{student_id}", response_model=Response[StudentInDB])
def read_student_by_id(
        student_id: int,
        db: Session = Depends(deps.get_db),
        current_user: SysUser = Depends(deps.get_current_user)  # 需要管理员权限
) -> Any:
    """
    (管理员) 根据ID获取单个学员信息。
    """
    student = crud_student.get(db, id=student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return Response(data=student)


@router.put("/{student_id}", response_model=Response[StudentInDB])
def update_student(
        *,
        db: Session = Depends(deps.get_db),
        student_id: int,
        student_in: StudentUpdate,
        current_user: SysUser = Depends(deps.get_current_user)  # 需要管理员权限
) -> Any:
    """
    (管理员) 更新学员信息（例如手机号）。
    """
    student = crud_student.get(db, id=student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    logger.info(f"Admin '{current_user.username}' is updating student ID {student_id}.")
    updated_student = crud_student.update(db, db_obj=student, obj_in=student_in)
    return Response(data=updated_student)


@router.delete("/{student_id}", response_model=Response)
def delete_student(
        *,
        db: Session = Depends(deps.get_db),
        student_id: int,
        current_user: SysUser = Depends(deps.get_current_user)  # 需要管理员权限
) -> Any:
    """

    (管理员) 删除一个学员。
    """
    student = crud_student.get(db, id=student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    logger.info(f"Admin '{current_user.username}' is deleting student ID {student_id}.")
    crud_student.remove(db, id=student_id)
    return Response(msg=f"Student with ID {student_id} deleted successfully.")