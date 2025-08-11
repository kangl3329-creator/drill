# app/crud/base.py
from typing import Any, Dict, Generic, List, Optional, Tuple, Type, TypeVar, Union
from pydantic import BaseModel
from sqlmodel import Session, SQLModel, select, func # 导入 select 和 func

ModelType = TypeVar("ModelType", bound=SQLModel)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(self, db: Session, id: Any) -> Optional[ModelType]:
        return db.get(self.model, id)

    def get_by_field(self, db: Session, *, field_name: str, field_value: Any) -> Optional[ModelType]:
        column = getattr(self.model, field_name, None)
        if column is None:
            raise AttributeError(f"Model '{self.model.__name__}' has no attribute '{field_name}'")
        statement = select(self.model).where(column == field_value)
        return db.execute(statement).scalar_one_or_none()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: CreateSchemaType) -> ModelType:
        db_obj = self.model.model_validate(obj_in)  # Pydantic v2
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
            self,
            db: Session,
            *,
            db_obj: ModelType,
            obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)  # Pydantic v2

        for field, value in update_data.items():
            setattr(db_obj, field, value)

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: int) -> ModelType:
        obj = db.get(self.model, id)
        db.delete(obj)
        db.commit()
        return obj

    # ✨ 使用 db.execute() 重写的分页方法
    def get_multi_paginated(
            self, db: Session, *, page: int = 1, size: int = 10
    ) -> Tuple[List[ModelType], int]:
        """
        获取分页后的数据列表以及总记录数。

        返回:
            一个元组 (items, total)。
        """
        if page < 1:
            page = 1
        if size < 1:
            size = 10

        skip = (page - 1) * size

        # 1. 查询总数
        # 创建查询总数的 statement
        total_statement = select(func.count()).select_from(self.model)
        # 执行 statement 并获取标量结果 (单个值)
        total_result = db.execute(total_statement)
        total = total_result.scalar_one()

        # 2. 查询当页数据
        # 创建查询数据的 statement
        items_statement = select(self.model).offset(skip).limit(size)
        # 执行 statement 并获取所有行的结果
        items_result = db.execute(items_statement)
        # 从结果中提取出 ORM 对象列表
        items = items_result.scalars().all()

        return items, total