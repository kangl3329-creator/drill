# app/schemas/like.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LikeBase(BaseModel):
    comment_id: Optional[int] = None
    game_id: Optional[int] = None
    task_id: Optional[int] = None
    camp: Optional[str] = None


class LikeCreate(LikeBase):
    pass


class LikeInDB(LikeBase):
    id: int
    create_at: datetime

    class Config:
        from_attributes = True