# app/schemas/student.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# 基础模型，包含所有可被用户创建或更新的字段
class StudentBase(BaseModel):
    user_name: str
    user_phone: Optional[str] = None

# 创建学员时使用的模型
class StudentCreate(StudentBase):
    # 和 Base 一样，因为不再需要提供密码
    pass

# 更新学员时使用的模型
# 通常不允许修改用户名，因为它可能是唯一标识
class StudentUpdate(BaseModel):
    user_phone: Optional[str] = None

# 从数据库返回给客户端时使用的模型
class StudentInDB(StudentBase):
    id: int
    create_at: datetime # 增加了 create_at 字段，方便前端展示

    class Config:
        from_attributes = True

# 学员登录时使用的模型
class StudentLogin(BaseModel):
    user_name: str
    user_phone: str