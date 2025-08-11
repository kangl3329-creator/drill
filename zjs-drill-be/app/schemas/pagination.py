# app/schemas/pagination.py
from typing import Generic, TypeVar, List
from pydantic import BaseModel, Field

# 创建一个类型变量，这样我们的分页模型可以用于任何类型的数据 (Case, User, etc.)
DataType = TypeVar('DataType')


class Page(BaseModel, Generic[DataType]):
    """
    通用分页响应模型。
    """
    items: List[DataType]  # 当前页的数据列表
    total: int  # 总记录数
    page: int  # 当前页码
    size: int  # 每页大小

    # Pydantic v2 中用于生成示例的配置
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "items": [
                        {"id": 1, "title": "Example Case 1"},
                        {"id": 2, "title": "Example Case 2"}
                    ],
                    "total": 100,
                    "page": 1,
                    "size": 10
                }
            ]
        }
    }