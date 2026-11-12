from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ...core.database import get_session
from ...core.text import fold
from ..catalog.models import DatasetState, Unit


class RecommendationRepository:
    def __init__(self, session: Session):
        self.session = session

    def catalog_loaded(self) -> bool:
        return self.session.get(DatasetState, 1) is not None

    def counts_by_type(self, district: str | None) -> dict[str, int]:
        query = select(Unit.type, func.count()).group_by(Unit.type)
        if district:
            query = query.where(func.catalog_fold(Unit.district) == fold(district))
        return dict(self.session.execute(query).all())


def get_recommendation_repository(session: Annotated[Session, Depends(get_session)]) -> RecommendationRepository:
    return RecommendationRepository(session)
