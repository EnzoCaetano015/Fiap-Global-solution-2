from datetime import datetime, timezone
from math import ceil
from pathlib import Path
from typing import Annotated

from fastapi import Depends

from .importer import load_catalog
from .repository import CatalogRepository, get_catalog_repository
from .schemas import CatalogMetadata, CatalogQuality, FieldCompleteness, Indicators, QualityGroup, SourceOut, UnitList, UnitOut, UnitType

NOT_LOADED = 'Base oficial ainda não carregada. Nenhum resultado real está disponível.'


class CatalogService:
    def __init__(self, repository: CatalogRepository):
        self.repository = repository

    def list_units(self, unit_type: UnitType | None, district: str | None,
                   q: str | None = None, page: int = 1, page_size: int = 20) -> UnitList:
        if self.repository.state() is None:
            return UnitList(status='not_loaded', message=NOT_LOADED, items=[], total=0,
                            page=page, page_size=page_size, total_pages=0)
        units, total = self.repository.list_units(unit_type.value if unit_type else None, district, q, page, page_size)
        return UnitList(status='loaded', message='Catálogo consultado.',
                        items=[UnitOut.model_validate(unit) for unit in units], total=total,
                        page=page, page_size=page_size, total_pages=ceil(total / page_size))

    def get_unit(self, unit_id: int) -> UnitOut | None:
        if self.repository.state() is None:
            return None
        unit = self.repository.get_unit(unit_id)
        return UnitOut.model_validate(unit) if unit is not None else None

    def indicators(self) -> Indicators:
        if self.repository.state() is None:
            return Indicators(status='not_loaded', message=NOT_LOADED,
                              total_units=None, by_type={}, by_district={}, missing_district_count=None)
        total, by_type, by_district, missing = self.repository.counts()
        return Indicators(status='loaded', message='Indicadores do catálogo, não de impacto social.',
                          total_units=total, by_type=by_type, by_district=by_district, missing_district_count=missing)

    def quality(self) -> CatalogQuality:
        as_of = datetime.now(timezone.utc).date()
        if self.repository.state() is None:
            return CatalogQuality(status='not_loaded', message=NOT_LOADED, as_of=as_of,
                                  total_units=None, summary=None, by_type=[], by_source=[])
        summary, by_type, by_source = self.repository.quality()
        def group(row, key=None, label=None):
            total = row['total_units']
            fields = {name: FieldCompleteness(present_count=row[name], missing_count=total-row[name],
                       completeness=round(row[name]/total, 6) if total else None)
                      for name in ['address', 'district', 'phone', 'email', 'opening_hours',
                                   'latitude', 'longitude', 'verified_on']}
            return QualityGroup(key=str(key if key is not None else row['key']),
                label=label or row['label'].split(' | ')[0], source_url=row.get('source_url'),
                total_units=total, fields=fields, oldest_verified_on=row['oldest_verified_on'],
                newest_verified_on=row['newest_verified_on'], unknown_verified_on_count=total-row['verified_on'])
        return CatalogQuality(status='loaded', message='Qualidade documental do catálogo; não mede atendimento ou cobertura territorial.',
            as_of=as_of, total_units=summary['total_units'], summary=group(summary, 'all', 'Catálogo completo'),
            by_type=[group(row) for row in by_type], by_source=[group(row) for row in by_source])

    def metadata(self) -> CatalogMetadata:
        state = self.repository.state()
        if state is None:
            return CatalogMetadata(status='not_loaded', message=NOT_LOADED, loaded_on=None,
                                   collected_on=None, total_units=None, types=[], districts=[], sources=[])
        sources = self.repository.sources()
        types, districts = self.repository.filter_options()
        total, _, _, _ = self.repository.counts()
        return CatalogMetadata(status='loaded', message='Recorte documental; confirme informações com a unidade.',
            loaded_on=state.loaded_on, collected_on=max((source.collected_on for source in sources), default=None),
            total_units=total, types=types, districts=districts,
            sources=[SourceOut.model_validate(source) for source in sources])


class CatalogImportService:
    def __init__(self, repository: CatalogRepository | None):
        self.repository = repository

    def import_file(self, path: Path, dry_run: bool = False) -> dict:
        catalog = load_catalog(path)
        if not dry_run:
            if self.repository is None:
                raise ValueError('Repositório obrigatório para importar.')
            sources = [{'id': source.id, 'url': str(source.url), 'collected_on': source.collected_on,
                        'notes': f'{source.title} | {source.notes or ""}'} for source in catalog.sources]
            units = []
            for unit in catalog.units:
                row = unit.model_dump()
                row['type'] = unit.type.value
                row['source_url'] = str(unit.source_url)
                units.append(row)
            self.repository.replace_catalog(sources, units, datetime.now(timezone.utc).date())
        return {'status': 'validated' if dry_run else 'imported', 'unit_count': len(catalog.units),
                'source_count': len(catalog.sources), 'collected_on': catalog.collected_on.isoformat()}


def get_catalog_service(repository: Annotated[CatalogRepository, Depends(get_catalog_repository)]) -> CatalogService:
    return CatalogService(repository)
