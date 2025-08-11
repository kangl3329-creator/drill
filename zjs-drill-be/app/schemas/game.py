# app/schemas/game.py

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum
from datetime import datetime

# 使用枚举来规范 'camp' 和 'task_step' 的值
class CampEnum(str, Enum):
    RED = "red"
    BLUE = "blue"
    NEUTRAL = "neutral"


# 用于创建和读取的基础 Schema
class GameBase(BaseModel):
    user_id: Optional[int] = None
    nick_name: Optional[str] = Field(default=None, description="玩家昵称，不填则由系统自动生成")
    camp: Optional[CampEnum] = None
    task_id:Optional[int] = None

# 用于创建的 Schema
class GameCreate(GameBase):
    pass

# 用于更新的 Schema，所有字段都是可选的
class GameUpdate(BaseModel):
    nick_name: Optional[str] = None
    camp: Optional[CampEnum] = None
    task_id: Optional[int] = None

# 从数据库返回数据的 Schema
class GameInDB(GameBase):
    id: int
    create_at: datetime

    class Config:
        from_attributes = True # Pydantic v2 的 orm_mode