from datetime import date
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, HttpUrl


class UnitType(str, Enum):
    CRAS = 'CRAS'
    CREAS = 'CREAS'
    CENTRO_POP = 'CENTRO_POP'


class UnitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    type: UnitType
    description: str | None
    address: str | None
    district: str | None
    phone: str | None
    email: str | None
    opening_hours: str | None
    latitude: float | None
    longitude: float | None
    source_url: HttpUrl
    verified_on: date | None


class CatalogStatus(BaseModel):
    status: Literal['not_loaded', 'loaded']
    message: str


class UnitList(CatalogStatus):
    items: list[UnitOut]
    total: int
    page: int
    page_size: int
    total_pages: int


class Indicators(CatalogStatus):
    total_units: int | None
    by_type: dict[str, int]
    by_district: dict[str, int]
    missing_district_count: int | None


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: HttpUrl
    collected_on: date
    notes: str | None


class CatalogMetadata(CatalogStatus):
    loaded_on: date | None
    collected_on: date | None
    total_units: int | None
    types: list[UnitType]
    districts: list[str]
    sources: list[SourceOut]


class FieldCompleteness(BaseModel):
    present_count: int
    missing_count: int
    completeness: float | None


class QualityGroup(BaseModel):
    key: str
    label: str
    source_url: HttpUrl | None = None
    total_units: int
    fields: dict[str, FieldCompleteness]
    oldest_verified_on: date | None
    newest_verified_on: date | None
    unknown_verified_on_count: int


class CatalogQuality(CatalogStatus):
    as_of: date
    total_units: int | None
    summary: QualityGroup | None
    by_type: list[QualityGroup]
    by_source: list[QualityGroup]
