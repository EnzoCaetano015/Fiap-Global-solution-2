```python
from typing import Annotated
from fastapi import Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from ...core.database import get_session
from .models import DatasetState, Unit

class CatalogRepository:
    def __init__(self, session: Session):
        self.session = session

    def is_loaded(self) -> bool:
        return self.session.get(DatasetState, 1) is not None

    def list_units(self, unit_type: str | None, district: str | None):
        query = select(Unit)
        if unit_type:
            query = query.where(Unit.type == unit_type)
        if district:
            query = query.where(func.lower(Unit.district) == district.strip().lower())
        return self.session.scalars(query.order_by(Unit.name, Unit.id)).all()

    def get_unit(self, unit_id: int):
        return self.session.get(Unit, unit_id)

    def counts(self):
        total = self.session.scalar(select(func.count()).select_from(Unit))
        by_type = dict(self.session.execute(select(Unit.type, func.count()).group_by(Unit.type)).all())
        by_district = dict(self.session.execute(
            select(func.coalesce(Unit.district, 'Não informado'), func.count()).group_by(Unit.district)
        ).all())
        return total, by_type, by_district

def get_catalog_repository(session: Annotated[Session, Depends(get_session)]) -> CatalogRepository:
    return CatalogRepository(session)
```
