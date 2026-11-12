import json
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from ...core.text import fold
from ..catalog.schemas import UnitType

DEFAULT_PROFILES_PATH = Path(__file__).resolve().parents[5] / 'data/recommendation/profiles.json'


class ServiceProfile(BaseModel):
    model_config = ConfigDict(extra='forbid')
    type: UnitType
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    keywords: list[str] = Field(min_length=1)
    sources: list[HttpUrl] = Field(min_length=1)
    evidence_terms: list[str] = Field(default_factory=list)
    excluded_contexts: list[str] = Field(default_factory=list)


class ProfileDocument(BaseModel):
    model_config = ConfigDict(extra='forbid')
    version: str = Field(min_length=1)
    method: Literal['tfidf-word-1-2-cosine', 'hybrid-evidence-tfidf-clauses']
    reviewed_on: date
    review_status: str
    minimum_similarity: float = Field(gt=0, le=1, allow_inf_nan=False)
    ambiguity_gap: float | None = Field(default=None, gt=0, le=1, allow_inf_nan=False)
    stop_words: list[str]
    synonyms: dict[str, str]
    profiles: list[ServiceProfile]

    @model_validator(mode='after')
    def complete_profiles(self):
        if len(self.profiles) != 3 or {profile.type for profile in self.profiles} != set(UnitType):
            raise ValueError('É necessário um perfil de cada tipo, sem duplicatas.')
        if any(not fold(alias) or not fold(target) for alias, target in self.synonyms.items()):
            raise ValueError('Sinônimos vazios são inválidos.')
        if self.method == 'hybrid-evidence-tfidf-clauses' and any(not profile.evidence_terms for profile in self.profiles):
            raise ValueError('Cada perfil híbrido precisa de evidências explícitas.')
        return self


def load_profiles(path: Path = DEFAULT_PROFILES_PATH) -> ProfileDocument:
    return ProfileDocument.model_validate(json.loads(path.read_text(encoding='utf-8')))
