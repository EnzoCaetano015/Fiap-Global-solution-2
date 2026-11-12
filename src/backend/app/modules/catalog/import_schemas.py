from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from ...core.text import fold
from .schemas import UnitOut


class ImportSource(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    id: int = Field(gt=0, le=2**53 - 1, strict=True)
    url: HttpUrl
    title: str = Field(min_length=1, max_length=200)
    collected_on: date
    notes: str | None = None


class ImportUnit(UnitOut):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    id: int = Field(gt=0, le=2**53 - 1, strict=True)
    source_id: int = Field(gt=0, le=2**53 - 1, strict=True)
    name: str = Field(min_length=1, max_length=200)
    address: str | None = Field(max_length=1000)
    district: str | None = Field(max_length=100)
    phone: str | None = Field(max_length=200)
    email: str | None = Field(max_length=200)
    opening_hours: str | None = Field(max_length=200)
    latitude: float | None = Field(ge=-90, le=90, allow_inf_nan=False)
    longitude: float | None = Field(ge=-180, le=180, allow_inf_nan=False)

    @model_validator(mode='after')
    def known_fields(self):
        for field in ['address', 'district', 'phone', 'email', 'opening_hours']:
            if getattr(self, field) == '':
                raise ValueError('Campos desconhecidos devem ser null, não strings vazias.')
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError('Coordenadas devem ser informadas em par ou ambas null.')
        return self


class CatalogDocument(BaseModel):
    model_config = ConfigDict(extra='forbid')
    schema_version: Literal[1]
    collected_on: date
    sources: list[ImportSource] = Field(min_length=1)
    units: list[ImportUnit] = Field(min_length=1)

    @model_validator(mode='after')
    def consistent_catalog(self):
        sources = {source.id: source for source in self.sources}
        if len(sources) != len(self.sources) or len({str(s.url) for s in self.sources}) != len(self.sources):
            raise ValueError('Fontes duplicadas.')
        if len({unit.id for unit in self.units}) != len(self.units):
            raise ValueError('Identificadores de unidade duplicados.')
        keys = [(unit.type, fold(unit.name)) for unit in self.units]
        if len(set(keys)) != len(keys):
            raise ValueError('Unidades duplicadas por tipo e nome normalizado.')
        if self.collected_on != max(source.collected_on for source in self.sources):
            raise ValueError('Data do catálogo diverge das fontes.')
        for unit in self.units:
            source = sources.get(unit.source_id)
            if source is None or unit.source_url != source.url:
                raise ValueError('Referência de origem da unidade inválida.')
            if unit.verified_on and unit.verified_on < source.collected_on:
                raise ValueError('Conferência documental anterior à coleta.')
        return self
