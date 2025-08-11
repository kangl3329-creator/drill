# app/crud/crud_score.py
from typing import Optional, List, Dict
from sqlmodel import Session, select, func # 导入 func
from app.crud.base import CRUDBase
from app.models.models import Score, Comment # 导入 Comment 模型
from app.schemas.score import ScoreCreate


class CRUDScore(CRUDBase[Score, ScoreCreate, ScoreCreate]):

    def get_by_unique_keys(
            self, db: Session, *, comment_id: int, type: str, lable: str
    ) -> Optional[Score]:
        """ 根据唯一组合键查询分数记录 """
        statement = select(self.model).where(
            self.model.comment_id == comment_id,
            self.model.type == type,
            self.model.lable == lable
        )
        return db.execute(statement).scalars().first()

    def upsert(self, db: Session, *, obj_in: ScoreCreate) -> Score:
        """
        存在即更新，不存在即创建 (Upsert)
        """
        existing_score = self.get_by_unique_keys(
            db,
            comment_id=obj_in.comment_id,
            type=obj_in.type,
            lable=obj_in.lable
        )

        if existing_score:
            # 记录存在，更新分数
            existing_score.score = obj_in.score
            db.add(existing_score)
            db.commit()
            db.refresh(existing_score)
            return existing_score
        else:
            # 记录不存在，创建新记录
            return self.create(db, obj_in=obj_in)

    def get_all_by_comment_id(self, db: Session, *, comment_id: int) -> List[Score]:
        """ 获取某个评论的所有评分记录 """
        statement = select(self.model).where(self.model.comment_id == comment_id)
        return [row[0] for row in db.execute(statement).all()]

    def get_total_score_by_comment_id(self, db: Session, *, comment_id: int) -> int:
        """
        计算并返回指定评论的总分。
        如果没有任何评分记录，则返回 0。
        """
        statement = select(func.sum(self.model.score)).where(
            self.model.comment_id == comment_id
        )
        total_score = db.execute(statement).scalar_one_or_none()

        # 如果没有评分记录，func.sum() 可能会返回 None，我们需要处理这种情况
        return total_score or 0

    def get_total_scores_by_camp(self, db: Session, *, task_id: Optional[str] = None) -> List[Dict]:
        """
        按阵营统计评论总分。
        可以按可选的 task_id 进行筛选。
        返回一个字典列表，例如: [{'camp': 'red', 'total_score': 150}, ...]
        """
        # 我们要查询的是阵营 (camp) 和该阵营的总分 (total_score)
        statement = (
            select(
                Comment.camp,
                func.sum(Score.score).label("total_score")
            )
            # 关键：将 Score 表与 Comment 表连接起来
            .join(Comment, Score.comment_id == Comment.id)
            # 按 camp 分组
            .group_by(Comment.camp)
            # 过滤掉 camp 为空或空字符串的记录
            .where(Comment.camp != None, Comment.camp != '')
        )

        # 如果提供了 task_id，则增加一个筛选条件
        if task_id:
            statement = statement.where(Comment.task_id == task_id)

        result = db.execute(statement).all()

        # 将结果转换为字典列表，方便 FastAPI 序列化
        return [
            {"camp": row.camp, "total_score": row.total_score or 0} for row in result
        ]


crud_score = CRUDScore(Score)