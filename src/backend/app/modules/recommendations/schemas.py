from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from ..catalog.schemas import UnitType


class RecommendationRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    need: str = Field(min_length=1, max_length=500)
    district: str | None = Field(default=None, min_length=1, max_length=100)


class RecommendationItem(BaseModel):
    type: UnitType
    title: str
    description: str
    score: float = Field(ge=0, le=1)
    reasons: list[str]
    matched_terms: list[str]
    sources: list[HttpUrl]
    available_unit_count: int = Field(ge=0)


class RecommendationResponse(BaseModel):
    status: Literal['available'] = 'available'
    outcome: Literal['matched', 'multiple_matches', 'no_match', 'no_units']
    message: str
    profile_version: str
    items: list[RecommendationItem]


class RecommendationUnavailable(BaseModel):
    status: Literal['unavailable'] = 'unavailable'
    reason: Literal['catalog_not_loaded', 'profiles_unavailable']
    message: str
