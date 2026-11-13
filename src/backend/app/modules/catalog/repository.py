from datetime import date
from typing import Annotated

from fastapi import Depends
from sqlalchemy import case, delete, func, or_, select
from sqlalchemy.orm import Session

from ...core.database import get_session
from ...core.text import fold
from .models import DatasetState, Source, Unit


class CatalogRepository:
    def __init__(self, session: Session):
        self.session = session

    def state(self):
        return self.session.get(DatasetState, 1)

    def list_units(self, unit_type: str | None, district: str | None,
                   q: str | None, page: int, page_size: int):
        query = select(Unit)
        if unit_type:
            query = query.where(Unit.type == unit_type)
        if district:
            query = query.where(func.catalog_fold(Unit.district) == fold(district))
        if q:
            # Treat SQL LIKE metacharacters literally, not as user-supplied patterns.
            term = fold(q).replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
            query = query.where(or_(func.catalog_fold(Unit.name).like(f'%{term}%', escape='\\'),
                                    func.catalog_fold(Unit.address).like(f'%{term}%', escape='\\')))
        total = self.session.scalar(select(func.count()).select_from(query.subquery()))
        if (page - 1) * page_size >= total:
            return [], total
        items = self.session.scalars(query.order_by(func.catalog_fold(Unit.name), Unit.id)
                                    .offset((page - 1) * page_size).limit(page_size)).all()
        return items, total

    def get_unit(self, unit_id: int):
        return self.session.get(Unit, unit_id)

    def counts(self):
        total = self.session.scalar(select(func.count()).select_from(Unit))
        by_type = dict(self.session.execute(select(Unit.type, func.count()).group_by(Unit.type)).all())
        by_district = dict(self.session.execute(select(Unit.district, func.count())
            .where(Unit.district.is_not(None)).group_by(Unit.district).order_by(Unit.district)).all())
        missing = self.session.scalar(select(func.count()).select_from(Unit).where(Unit.district.is_(None)))
        return total, by_type, by_district, missing

    def quality(self):
        """Aggregate in SQL; a LEFT JOIN retains sources with zero units."""
        fields = ['address', 'district', 'phone', 'email', 'opening_hours',
                  'latitude', 'longitude', 'verified_on']
        def columns():
            result = [func.count(Unit.id).label('total_units'),
                      func.min(Unit.verified_on).label('oldest_verified_on'),
                      func.max(Unit.verified_on).label('newest_verified_on')]
            for name in fields:
                column = getattr(Unit, name)
                present = column.is_not(None)
                if name in ['address', 'district', 'phone', 'email', 'opening_hours']:
                    present = present & (func.length(func.trim(column)) > 0)
                result.append(func.coalesce(func.sum(case((present, 1), else_=0)), 0).label(name))
            return result
        summary = dict(self.session.execute(select(*columns()).select_from(Unit)).mappings().one())
        by_type = [dict(row) for row in self.session.execute(
            select(Unit.type.label('key'), Unit.type.label('label'), *columns())
            .group_by(Unit.type).order_by(Unit.type)).mappings()]
        by_source = [dict(row) for row in self.session.execute(
            select(Source.id.label('key'), func.coalesce(func.nullif(func.trim(Source.notes), ''), 'Fonte sem título').label('label'),
                   Source.url.label('source_url'), *columns())
            .select_from(Source).outerjoin(Unit, Unit.source_id == Source.id)
            .group_by(Source.id, Source.notes, Source.url).order_by(func.coalesce(Source.notes, ''), Source.id)).mappings()]
        return summary, by_type, by_source

    def sources(self):
        return self.session.scalars(select(Source).order_by(Source.url)).all()

    def filter_options(self):
        types = self.session.scalars(select(Unit.type).distinct().order_by(Unit.type)).all()
        districts = self.session.scalars(select(Unit.district).where(Unit.district.is_not(None))
                                         .distinct().order_by(func.catalog_fold(Unit.district))).all()
        return types, districts

    def replace_catalog(self, sources: list[dict], units: list[dict], loaded_on: date):
        """The single transaction preserves the old catalog on any failure."""
        with self.session.begin():
            self.session.execute(delete(DatasetState))
            self.session.execute(delete(Unit))
            self.session.execute(delete(Source))
            self.session.add_all(Source(**row) for row in sources)
            self.session.flush()
            self.session.add_all(Unit(**row) for row in units)
            self.session.flush()
            self.session.add(DatasetState(id=1, loaded_on=loaded_on))


def get_catalog_repository(session: Annotated[Session, Depends(get_session)]) -> CatalogRepository:
    return CatalogRepository(session)
