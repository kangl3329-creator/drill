# app/schemas/score.py
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime

# 使用枚举规范评分类型
class ScoreTypeEnum(str, Enum):
    QUANTITY = "quantity"
    SPECIFIC = "specific"
    STRATEGY = "strategy"
    TEAM = "team"
    HOT = "hot"
    INTERACT = "interact"

# 基础 Schema
class ScoreBase(BaseModel):
    comment_id: Optional[int] = None
    type: ScoreTypeEnum
    lable: str # 标签内容比较多，直接用字符串
    score: int

# 创建 Schema
class ScoreCreate(ScoreBase):
    pass

# 用于查询某个评论所有分数的返回 Schema
class ScoreInDB(ScoreBase):
    id: int
    create_at: datetime

    class Config:
        from_attributes = True