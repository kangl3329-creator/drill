# app/schemas/task.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# 基础模型，包含所有可以被用户创建或更新的字段
class TaskBase(BaseModel):
    task_no: Optional[str] = None
    task_name: Optional[str] = None # <-- 1. 设为可选
    case_id: Optional[int] = None
    camp_number: Optional[int] = None
    red_number: Optional[int] = None
    blue_number: Optional[int] = None
    neutral_number: Optional[int] = None
    duration: Optional[int] = None
    task_state: Optional[int] = Field(default=1, ge=1, le=5)

# 创建任务时使用的模型
class TaskCreate(TaskBase):
    # 重写 task_no 和 task_name，使其在创建模型中完全不被需要
    task_no: Optional[str] = Field(default=None, exclude=True)
    task_name: Optional[str] = Field(default=None, exclude=True) # <-- 3. 排除 task_name
    pass

# 更新任务时使用的模型
# 所有字段都是可选的
class TaskUpdate(BaseModel):
    task_no: Optional[str] = None
    task_name: Optional[str] = None
    case_id: Optional[int] = None
    camp_number: Optional[int] = None
    red_number: Optional[int] = None
    blue_number: Optional[int] = None
    neutral_number: Optional[int] = None
    duration: Optional[int] = None
    # -- 状态: 1 = 准备, 2 = 开始, 3 = 结束
    task_state: Optional[int] = Field(default=None, ge=1, le=5)

# 从数据库返回给客户端时使用的模型
class TaskInDB(TaskBase):
    id: int
    task_no: str
    create_by: str
    create_at: datetime

    class Config:
        from_attributes = True