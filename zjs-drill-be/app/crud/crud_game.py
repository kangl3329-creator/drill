# app/crud/crud_game.py (最终修正版)

from sqlmodel import Session, select
from typing import Optional

from app.crud.base import CRUDBase
from app.models.models import Game
from app.schemas.game import GameCreate, GameUpdate


class CRUDGame(CRUDBase[Game, GameCreate, GameUpdate]):

    # --- 确保 get_by_user_and_task 是一个普通的实例方法 ---
    # --- 移除它上面的任何装饰器 (如 @staticmethod) ---
    def get_by_user_and_task(self, db: Session, *, user_id: str, task_id: str) -> Optional[Game]:
        """
        根据 user_id 和 task_id 查找游戏记录。
        """
        if not user_id or not task_id:
            return None

        # 注意：这里我们应该使用 self.model，而不是硬编码的 Game
        # 这使得这个方法更加通用和符合CRUDBase的设计
        statement = select(self.model).where(
            self.model.user_id == user_id,
            self.model.task_id == task_id
        )

        result = db.execute(statement)
        return result.scalars().first()

    def upsert(self, db: Session, *, obj_in: GameCreate) -> Game:
        """
        根据 user_id 和 task_id 查找记录。
        - 如果找到，则更新记录（但不更新 nick_name）。
        - 如果未找到，则创建新记录。
        """
        existing_game = self.get_by_user_and_task(
            db, user_id=obj_in.user_id, task_id=obj_in.task_id
        )

        if existing_game:
            update_data = obj_in.model_dump(exclude={"nick_name"}, exclude_unset=True)
            return self.update(db, db_obj=existing_game, obj_in=update_data)
        else:
            return self.create(db, obj_in=obj_in)


# 创建 CRUDGame 的实例
crud_game = CRUDGame(Game)