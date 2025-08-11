# app/models/models.py
from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime
from app.utils.time_utils import get_shanghai_time # <-- 1. 导入我们的新函数

# 你的表定义有 'drill.' 前缀，这代表数据库名(schema)
# 我们在 __table_args__ 中指定它
table_args = {"schema": "drill"}

class SysUser(SQLModel, table=True):
    __tablename__ = "t_sys_user"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(..., max_length=255, unique=True, index=True)
    password: str = Field(..., max_length=255)
    role_id: int = Field(default=0)
    create_by: str = Field(default="", max_length=100)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)

class SysRole(SQLModel, table=True):
    __tablename__ = "t_sys_role"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    role_code: str = Field(..., max_length=11, unique=True, index=True)
    role_name: Optional[str] = Field(default=None, max_length=11)
    create_by: str = Field(default="", max_length=100)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)

# 新增 Case 模型
class Case(SQLModel, table=True):
    __tablename__ = "t_case"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    no: str = Field(default="", max_length=255)
    title: str = Field(default="", max_length=255)
    subtitle: str = Field(default="", max_length=255)
    content: str = Field(default="", max_length=8000)
    image_url: str = Field(default="", max_length=255)
    video_url: str = Field(default="", max_length=255)
    theme: str = Field(default="", max_length=255)
    red_target: str = Field(default="", max_length=1000)
    blue_target: str = Field(default="", max_length=1000)
    argument: str = Field(default="", max_length=1000)
    create_by: str = Field(default="", max_length=100)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)

class Task(SQLModel, table=True):
    __tablename__ = "t_task"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    task_no: str = Field(default="", max_length=255)
    task_name: str = Field(default="", max_length=255)
    case_id: int = Field(default=0)
    camp_number: Optional[int] = Field(default=None)
    red_number: Optional[int] = Field(default=None)
    blue_number: Optional[int] = Field(default=None)
    neutral_number: Optional[int] = Field(default=None)
    duration: Optional[int] = Field(default=None)
    task_state: Optional[int] = Field(default=1)
    create_by: str = Field(default="", max_length=100)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)

class Student(SQLModel, table=True):
    __tablename__ = "t_student"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    user_name: str = Field(..., max_length=255, unique=True, index=True)
    user_phone: Optional[str] = Field(default=None, max_length=11)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)

# 新增 Game 模型
class Game(SQLModel, table=True):
    __tablename__ = "t_geme" # 映射到你的表名
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(default=0)
    nick_name: str = Field(..., max_length=255)
    camp: Optional[str] = Field(default=None, max_length=11)
    task_id: int = Field(default=0)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)

# 新增 Comment 模型
class Comment(SQLModel, table=True):
    __tablename__ = "t_comment"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    parent_id: int = Field(default=0)
    game_id: int = Field(default=0)
    task_id: int = Field(default=0)
    camp: Optional[str] = Field(default=None, max_length=11)
    comment: str = Field(default="", max_length=1000)
    effective: bool = Field(default=False)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)

# 新增 Like 模型
class Like(SQLModel, table=True):
    __tablename__ = "t_like"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    comment_id: int = Field(default=0)
    game_id: int = Field(default=0)
    task_id: int = Field(default=0)
    camp: Optional[str] = Field(default=None, max_length=11)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)


class Score(SQLModel, table=True):
    __tablename__ = "t_score"
    __table_args__ = table_args

    id: Optional[int] = Field(default=None, primary_key=True)
    comment_id: int = Field(default=0)
    type: Optional[str] = Field(default=None, max_length=11)
    lable: Optional[str] = Field(default=None, max_length=255)
    score: Optional[int] = Field(default=None)
    create_at: datetime = Field(default_factory=get_shanghai_time, nullable=False)
