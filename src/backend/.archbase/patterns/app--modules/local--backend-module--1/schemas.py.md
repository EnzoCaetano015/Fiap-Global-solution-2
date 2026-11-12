```python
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


class Indicators(CatalogStatus):
    total_units: int | None
    by_type: dict[str, int]
    by_district: dict[str, int]
```
