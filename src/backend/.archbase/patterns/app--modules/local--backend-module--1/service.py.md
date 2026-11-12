```python
from typing import Annotated
from fastapi import Depends
from .repository import CatalogRepository, get_catalog_repository
from .schemas import Indicators, UnitList, UnitOut, UnitType

NOT_LOADED = 'Base oficial ainda não carregada. Nenhum resultado real está disponível.'

class CatalogService:
    def __init__(self, repository: CatalogRepository):
        self.repository = repository

    def list_units(self, unit_type: UnitType | None, district: str | None) -> UnitList:
        if not self.repository.is_loaded():
            return UnitList(status='not_loaded', message=NOT_LOADED, items=[], total=0)
        units = self.repository.list_units(unit_type.value if unit_type else None, district)
        items = [UnitOut.model_validate(unit) for unit in units]
        return UnitList(status='loaded', message='Catálogo consultado.', items=items, total=len(items))

    def get_unit(self, unit_id: int) -> UnitOut | None:
        if not self.repository.is_loaded():
            return None
        unit = self.repository.get_unit(unit_id)
        return UnitOut.model_validate(unit) if unit is not None else None

    def indicators(self) -> Indicators:
        if not self.repository.is_loaded():
            return Indicators(status='not_loaded', message=NOT_LOADED,
                              total_units=None, by_type={}, by_district={})
        total, by_type, by_district = self.repository.counts()
        return Indicators(status='loaded', message='Indicadores do catálogo, não de impacto social.',
                          total_units=total, by_type=by_type, by_district=by_district)

def get_catalog_service(repository: Annotated[CatalogRepository, Depends(get_catalog_repository)]) -> CatalogService:
    return CatalogService(repository)
```
