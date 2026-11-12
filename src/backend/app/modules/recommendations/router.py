from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from .schemas import RecommendationRequest, RecommendationResponse, RecommendationUnavailable
from .service import RecommendationNotReady, RecommendationService, get_recommendation_service

router = APIRouter(tags=['Recomendação'])


@router.post('/recommendations', response_model=RecommendationResponse,
             responses={503: {'model': RecommendationUnavailable}})
def recommendations(request: RecommendationRequest,
                    service: Annotated[RecommendationService, Depends(get_recommendation_service)]):
    try:
        return service.recommend(request)
    except RecommendationNotReady as error:
        body = RecommendationUnavailable(reason=error.reason, message=error.message)
        return JSONResponse(status_code=503, content=body.model_dump())
