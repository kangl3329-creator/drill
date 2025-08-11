# app/crud/crud_role.py
from app.crud.base import CRUDBase
from app.models.models import SysRole
from app.schemas.role import RoleCreate, RoleUpdate

class CRUDRole(CRUDBase[SysRole, RoleCreate, RoleUpdate]):
    pass

crud_role = CRUDRole(SysRole)