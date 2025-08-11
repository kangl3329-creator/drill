# app/crud/crud_task.py (修正版)
from app.crud.base import CRUDBase
from app.models.models import Task
from pydantic import BaseModel

# 由于我们目前没有通过API来创建或更新Task，
# 我们可以使用一个空的BaseModel作为占位符给泛型。
class TaskCreate(BaseModel):
    pass

class TaskUpdate(BaseModel):
    pass

# 定义一个继承自 CRUDBase 的 CRUDTask 类
class CRUDTask(CRUDBase[Task, TaskCreate, TaskUpdate]):
    # 因为我们目前没有针对 Task 的特殊查询需求，
    # 所以类体可以是空的，直接 pass 即可。
    # 它会自动继承 CRUDBase 中的所有方法，包括 get, get_multi, create, update, remove。
    pass

# 创建 CRUDTask 类的实例，供其他模块使用
crud_task = CRUDTask(Task)