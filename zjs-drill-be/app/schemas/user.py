from pydantic import BaseModel
from typing import Optional


class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    password: str


class UserInDB(UserBase):
    id: int

    class Config:
        from_attributes = True  # Pydantic v2 a.k.a orm_mode

class UserInfo(BaseModel):
    id: int
    username: str
    # 在这里可以添加其他安全字段，如 email, avatar_url 等