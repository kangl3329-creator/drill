# app/crud/crud_like.py
from typing import Optional
from sqlmodel import Session, select, func
from app.crud.base import CRUDBase
from app.models.models import Like
from app.schemas.like import LikeCreate


class CRUDLike(CRUDBase[Like, LikeCreate, LikeCreate]):

    def get_by_comment_and_game(
            self, db: Session, *, comment_id: int, game_id: str
    ) -> Optional[Like]:
        """ 根据 comment_id 和 game_id 查找唯一的点赞记录。 """
        statement = select(self.model).where(
            self.model.comment_id == comment_id,
            self.model.game_id == game_id
        )
        return db.execute(statement).scalars().first()

    def count_by_comment_id(self, db: Session, *, comment_id: int) -> int:
        """ 统计某条评论的总点赞数。 """
        statement = select(func.count(self.model.id)).where(self.model.comment_id == comment_id)
        # .scalar_one() 适合用于 count(*) 这种必定返回单个值的查询
        return db.execute(statement).scalar_one()

    def remove_by_comment_and_game(
            self, db: Session, *, comment_id: int, game_id: str
    ) -> Optional[Like]:
        """ 根据 comment_id 和 game_id 删除唯一的点赞记录。 """
        obj = self.get_by_comment_and_game(db, comment_id=comment_id, game_id=game_id)
        if obj:
            db.delete(obj)
            db.commit()
        return obj


crud_like = CRUDLike(Like)