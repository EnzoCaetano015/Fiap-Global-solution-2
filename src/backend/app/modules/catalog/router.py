from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Path, Query
from ...core.schemas import ErrorResponse
from .schemas import CatalogMetadata, CatalogQuality, Indicators, UnitList, UnitOut, UnitType
from .service import CatalogService, get_catalog_service

router = APIRouter(tags=['Catálogo'])
Service = Annotated[CatalogService, Depends(get_catalog_service)]

@router.get('/units', response_model=UnitList)
def units(service: Service, type: UnitType | None = None,
          district: Annotated[str | None, Query(min_length=1, max_length=100, pattern=r'.*\S.*')] = None,
          q: Annotated[str | None, Query(min_length=1, max_length=200, pattern=r'.*\S.*')] = None,
          page: Annotated[int, Query(ge=1)] = 1,
          page_size: Annotated[int, Query(ge=1, le=100)] = 20):
    return service.list_units(type, district, q, page, page_size)

@router.get('/units/{unit_id}', response_model=UnitOut, responses={404: {'model': ErrorResponse}})
def unit(service: Service, unit_id: Annotated[int, Path(gt=0, le=2**53 - 1)]):
    result = service.get_unit(unit_id)
    if result is None:
        raise HTTPException(status_code=404, detail='Unidade não encontrada no catálogo disponível.')
    return result

@router.get('/indicators', response_model=Indicators)
def indicators(service: Service):
    return service.indicators()


@router.get('/catalog/metadata', response_model=CatalogMetadata)
def metadata(service: Service):
    return service.metadata()


@router.get('/catalog/quality', response_model=CatalogQuality)
def quality(service: Service):
    return service.quality()
