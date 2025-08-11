# app/crud/crud_case.py
from app.crud.base import CRUDBase
from app.models.models import Case
from app.schemas.case import CaseCreate, CaseUpdate

class CRUDCase(CRUDBase[Case, CaseCreate, CaseUpdate]):
    pass

crud_case = CRUDCase(Case)