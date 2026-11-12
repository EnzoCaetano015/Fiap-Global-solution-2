from typing import Annotated

from fastapi import Depends

from .engine import get_engine
from .repository import RecommendationRepository, get_recommendation_repository
from .schemas import RecommendationItem, RecommendationRequest, RecommendationResponse


class RecommendationNotReady(Exception):
    def __init__(self, reason: str, message: str):
        self.reason = reason
        self.message = message


class RecommendationService:
    def __init__(self, repository: RecommendationRepository):
        self.repository = repository

    def recommend(self, request: RecommendationRequest) -> RecommendationResponse:
        if not self.repository.catalog_loaded():
            raise RecommendationNotReady('catalog_not_loaded', 'O catálogo ainda não está disponível para orientação.')
        try:
            engine = get_engine()
        except (ValueError, OSError):
            raise RecommendationNotReady('profiles_unavailable', 'Os perfis de serviço estão temporariamente indisponíveis.') from None
        matches = engine.recommend(request.need)
        if not matches:
            return RecommendationResponse(outcome='no_match', message='Não encontramos correspondência suficiente. Reformule sua necessidade ou consulte o catálogo.',
                                          profile_version=engine.document.version, items=[])
        counts = self.repository.counts_by_type(request.district)
        items = [RecommendationItem(type=match.profile.type, title=match.profile.title,
            description=match.profile.description, score=match.score, matched_terms=list(match.matched_terms),
            reasons=['Há correspondência textual com o perfil público deste tipo de serviço.', match.profile.description],
            sources=match.profile.sources, available_unit_count=counts.get(match.profile.type.value, 0)) for match in matches]
        if not any(item.available_unit_count for item in items):
            outcome, message = 'no_units', 'Há correspondência com um tipo de serviço, mas não há unidades registradas para o filtro informado. O território não foi ampliado.'
        elif len(items) > 1:
            outcome, message = 'multiple_matches', 'Mais de um tipo de serviço pode estar relacionado ao seu texto. Consulte as explicações e as fontes.'
        else:
            outcome, message = 'matched', 'Este tipo de serviço tem correspondência textual com a necessidade informada.'
        return RecommendationResponse(outcome=outcome, message=message, profile_version=engine.document.version, items=items)


def get_recommendation_service(repository: Annotated[RecommendationRepository, Depends(get_recommendation_repository)]) -> RecommendationService:
    return RecommendationService(repository)
