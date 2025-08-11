# app/schemas/comment.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# 用于创建和读取的基础 Schema
class CommentBase(BaseModel):
    game_id: Optional[int] = None
    comment: str
    parent_id: Optional[int] = 0
    task_id: Optional[int] = None
    camp: Optional[str] = None
    effective: Optional[bool] = False

# 用于创建的 Schema
class CommentCreate(CommentBase):
    pass

# 用于更新的 Schema
class CommentUpdate(BaseModel):
    comment: Optional[str] = None
    effective: Optional[bool] = None

# 从数据库返回数据的 Schema
class CommentInDB(CommentBase):
    id: int
    create_at: datetime
    nick_name: str = "未知用户" # 提供一个默认值
    like_count: int = 0  # 假设我们仍然需要这个字段，即使没有点赞表API
    effective: Optional[bool] = None

    class Config:
        from_attributes = True

# 用于分页结果的 Schema
class CommentPage(BaseModel):
    items: List[CommentInDB]
    total: int

# --- 新增热评的 Schema ---
class HotComment(CommentInDB):
    # CommentInDB 已经有 like_count，我们再加一个 reply_count
    reply_count: int = 0