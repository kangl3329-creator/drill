# app/crud/crud_student.py
from sqlmodel import Session, select
from app.crud.base import CRUDBase
from app.models.models import Student
from app.schemas.student import StudentCreate, StudentUpdate, StudentLogin  # 1. 导入 StudentLogin


class CRUDStudent(CRUDBase[Student, StudentCreate, StudentUpdate]):

    @staticmethod
    def get_by_username(db: Session, *, user_name: str) -> Student | None:
        """根据学员用户名获取学员信息"""
        statement = select(Student).where(Student.user_name == user_name)
        return db.execute(statement).scalar_one_or_none()

    # --- 更新/创建 authenticate 方法为 get_or_create ---
    def get_or_create(self, db: Session, *, student_in: StudentLogin) -> Student:
        """
        根据用户名获取学员，如果不存在则创建。
        注意：这里的逻辑是，如果用户名存在，我们假设就是同一个人，不再校验手机号。
        如果需要更严格的校验，可以调整逻辑。
        """
        # 1. 优先按用户名查找
        db_student = self.get_by_username(db, user_name=student_in.user_name)

        # 2. 如果找到了，直接返回该学员
        if db_student:
            return db_student

        # 3. 如果没找到，创建一个新的学员
        # 注意：StudentCreate 需要 user_name 和 user_phone
        # 而 student_in (StudentLogin 类型) 正好包含这两个字段
        student_create_data = StudentCreate(
            user_name=student_in.user_name,
            user_phone=student_in.user_phone
        )
        # 调用基类的 create 方法来创建
        return super().create(db, obj_in=student_create_data)

    # 旧的 authenticate 方法可以删除了，因为 get_or_create 覆盖了其功能
    # def authenticate(...)


crud_student = CRUDStudent(Student)