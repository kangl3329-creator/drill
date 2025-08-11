# app/crud/crud_user.py
from sqlmodel import Session, select
from app.crud.base import CRUDBase
from app.models.models import SysUser
from app.schemas.user import UserCreate

class CRUDUser(CRUDBase[SysUser, UserCreate, UserCreate]):
    @staticmethod
    def get_by_username(db: Session, *, username: str) -> SysUser | None:
        statement = select(SysUser).where(SysUser.username == username)
        return db.execute(statement).scalar_one_or_none()


crud_user = CRUDUser(SysUser)