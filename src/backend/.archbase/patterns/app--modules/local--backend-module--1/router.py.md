```python
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Path, Query
from ...core.schemas import ErrorResponse
from .schemas import Indicators, UnitList, UnitOut, UnitType
from .service import CatalogService, get_catalog_service

router = APIRouter(tags=['Catálogo'])
Service = Annotated[CatalogService, Depends(get_catalog_service)]

@router.get('/units', response_model=UnitList)
def units(service: Service, type: UnitType | None = None,
          district: Annotated[str | None, Query(min_length=1, max_length=100, pattern=r'.*\S.*')] = None):
    return service.list_units(type, district)

@router.get('/units/{unit_id}', response_model=UnitOut, responses={404: {'model': ErrorResponse}})
def unit(service: Service, unit_id: Annotated[int, Path(gt=0)]):
    result = service.get_unit(unit_id)
    if result is None:
        raise HTTPException(status_code=404, detail='Unidade não encontrada no catálogo disponível.')
    return result

@router.get('/indicators', response_model=Indicators)
def indicators(service: Service):
    return service.indicators()
```
