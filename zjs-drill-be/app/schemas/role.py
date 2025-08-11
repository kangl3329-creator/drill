from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class RoleBase(BaseModel):
    role_code: str
    role_name: Optional[str] = None

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    role_name: Optional[str] = None

class RoleInDB(RoleBase):
    id: int
    create_by: str
    create_at: datetime

    class Config:
        from_attributes = True