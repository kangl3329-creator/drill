# app/crud/crud_comment.py
from typing import List, Tuple, Optional, Any, Sequence

from sqlmodel import Session, select, func
from app.crud.base import CRUDBase
from app.models.models import Comment, Like # 导入 Like 模型
from app.schemas.comment import CommentCreate, CommentUpdate

class CRUDComment(CRUDBase[Comment, CommentCreate, CommentUpdate]):

    def get_multi_with_filters(
            self,
            db: Session,
            *,
            task_id: Optional[str] = None,
            game_id: Optional[str] = None,
            camp: Optional[str] = None,
            parent_id: Optional[int] = None,
            skip: int = 0,
            limit: int = 100
    ) -> Tuple[List[Comment], int]:
        """
        根据多个可选条件进行筛选，并返回带总数的分页结果。
        """
        statement = select(self.model)
        count_statement = select(func.count()).select_from(self.model)

        if task_id is not None:
            statement = statement.where(self.model.task_id == task_id)
            count_statement = count_statement.where(self.model.task_id == task_id)

        if game_id is not None:
            statement = statement.where(self.model.game_id == game_id)
            count_statement = count_statement.where(self.model.game_id == game_id)

        if camp is not None:
            statement = statement.where(self.model.camp == camp)
            count_statement = count_statement.where(self.model.camp == camp)

        if parent_id is not None:
            statement = statement.where(self.model.parent_id == parent_id)
            count_statement = count_statement.where(self.model.parent_id == parent_id)

        total = db.execute(count_statement).scalar_one()

        statement = statement.order_by(self.model.create_at.desc()).offset(skip).limit(limit)
        result = db.execute(statement)
        items = [row[0] for row in result.all()]

        return items, total

    @staticmethod
    def get_hot_comments(db: Session, hot_threshold: int = 10, limit: int = 10) -> List[Tuple[Comment, int, int]]:
        """
        查询热评 (使用嵌套子查询，兼容所有MySQL版本)。
        热度 = 点赞数 + 回复数。
        返回一个元组列表: (Comment对象, 点赞数, 回复数)
        """

        # --- 子查询 1: 计算点赞数 ---
        like_subquery = (
            select(
                Like.comment_id,
                func.count(Like.id).label("like_count")
            )
            .group_by(Like.comment_id)
            .subquery("like_counts")  # .subquery() 生成一个可被JOIN的子查询
        )

        # --- 子查询 2: 计算回复数 ---
        reply_subquery = (
            select(
                Comment.parent_id,
                func.count(Comment.id).label("reply_count")
            )
            .where(Comment.parent_id != 0)
            .group_by(Comment.parent_id)
            .subquery("reply_counts")
        )

        # --- 内层查询：JOIN并计算出所有顶级评论的热度 ---
        # 我们在这里计算出每一行的点赞数和回复数
        inner_query = (
            select(
                Comment,
                func.coalesce(like_subquery.c.like_count, 0).label("total_likes"),
                func.coalesce(reply_subquery.c.reply_count, 0).label("total_replies")
            )
            .where(Comment.parent_id == 0)
            .outerjoin(like_subquery, Comment.id == like_subquery.c.comment_id)
            .outerjoin(reply_subquery, Comment.id == reply_subquery.c.parent_id)
            .subquery("main_query")  # 将整个内层查询也变成一个子查询
        )

        # --- 外层查询：在内层查询的结果上进行筛选、排序和限制 ---
        # 我们现在可以自由地引用内层查询中定义的别名，如 total_likes, total_replies
        hotness_expr = inner_query.c.total_likes + inner_query.c.total_replies

        outer_query = (
            select(
                # 我们需要从子查询结果中，再次明确地选择出我们需要的列
                inner_query.c,  # .c 属性可以访问子查询的所有列
            )
            .where(hotness_expr >= hot_threshold)  # 在 WHERE 子句中筛选
            .order_by(hotness_expr.desc())  # 在 ORDER BY 子句中排序
            .limit(limit)
        )

        # SQLAlchemy v2 风格的执行和结果提取
        # result.all() 返回 Row 对象的列表
        # 每个 Row 对象包含我们 select 的所有列，可以通过名字或索引访问
        # e.g., row.total_likes, row.total_replies
        # 我们需要将 Comment ORM 对象从 Row 中提取出来
        result_rows = db.execute(outer_query).all()

        # 组装最终结果
        final_result = []
        for row in result_rows:
            # Comment 的所有字段都在 row 中，SQLAlchemy 会自动映射
            comment_obj = Comment.from_orm(row)
            final_result.append((comment_obj, row.total_likes, row.total_replies))

        return final_result

crud_comment = CRUDComment(Comment)