from pydantic import BaseModel
from typing import Generic, TypeVar, Optional

T = TypeVar('T')

class Response(BaseModel, Generic[T]):
    code: int = 200
    msg: str = "Success"
    data: Optional[T] = None