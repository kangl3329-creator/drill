# app/schemas/case.py (简化版)
from pydantic import BaseModel, Field
from typing import Optional, List # List 不再需要用于 image_url
from datetime import datetime

# Case 的基础字段
class CaseBase(BaseModel):
    no: str
    title: str
    subtitle: Optional[str] = ""
    content: Optional[str] = ""
    # 将 image_url 的类型改回 Optional[str]
    image_url: Optional[str] = ""
    video_url: Optional[str] = ""
    theme: Optional[str] = ""
    red_target: Optional[str] = ""
    blue_target: Optional[str] = ""
    argument: Optional[str] = ""

# 创建时使用的 Schema
class CaseCreate(CaseBase):
    pass

# 更新时使用的 Schema (所有字段可选)
class CaseUpdate(BaseModel):
    no: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    content: Optional[str] = None
    # 同样，类型改为 Optional[str]
    image_url: Optional[str] = None
    video_url: Optional[str] = None
    theme: Optional[str] = None
    red_target: Optional[str] = None
    blue_target: Optional[str] = None
    argument: Optional[str] = None

# 从数据库返回数据的 Schema
class CaseInDB(CaseBase):
    id: int
    create_by: str
    create_at: datetime

    class Config:
        from_attributes = True
