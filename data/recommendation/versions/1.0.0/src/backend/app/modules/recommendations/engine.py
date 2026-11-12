"""Read-only retrieval over three public service profiles; never learns from queries."""
import re
from dataclasses import dataclass
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ...core.text import fold
from .profiles import ProfileDocument, ServiceProfile, load_profiles


@dataclass(frozen=True)
class ProfileMatch:
    profile: ServiceProfile
    score: float
    matched_terms: tuple[str, ...]


def select_matches(ranked: list[ProfileMatch], minimum: float, gap: float) -> list[ProfileMatch]:
    if not ranked or ranked[0].score < minimum:
        return []
    # Tolerance only handles binary floating-point at the strict gap boundary.
    if len(ranked) > 1 and ranked[1].score >= minimum and ranked[0].score - ranked[1].score < gap - 1e-12:
        return ranked[:2]
    return ranked[:1]


class RecommendationEngine:
    def __init__(self, document: ProfileDocument):
        self.document = document
        self.aliases = sorted(((fold(alias), fold(target)) for alias, target in document.synonyms.items()),
                              key=lambda row: (-len(row[0]), row[0]))
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents='unicode',
                                          stop_words=[fold(word) for word in document.stop_words], sublinear_tf=True)
        corpus = [self.normalize(' '.join([profile.title, profile.description, *profile.keywords]))
                  for profile in document.profiles]
        self.matrix = self.vectorizer.fit_transform(corpus)
        self.features = self.vectorizer.get_feature_names_out()

    def normalize(self, text: str) -> str:
        text = fold(text)
        # Each alias is expanded once; no user-dependent additions to vocabulary.
        for alias, target in self.aliases:
            if alias != target:
                text = re.sub(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', target, text)
        return text

    def rank(self, need: str) -> list[ProfileMatch]:
        query = self.vectorizer.transform([self.normalize(need)])
        scores = cosine_similarity(query, self.matrix).ravel()
        matches = []
        for index, profile in enumerate(self.document.profiles):
            contributions = self.matrix[index].multiply(query).tocoo()
            terms = sorted(zip(contributions.col, contributions.data), key=lambda item: (-item[1], self.features[item[0]]))
            # Prefer phrases to their redundant constituent words in explanations.
            phrases = [str(self.features[column]) for column, _ in terms if ' ' in self.features[column]]
            singles = [str(self.features[column]) for column, _ in terms
                       if ' ' not in self.features[column] and not any(self.features[column] in phrase.split() for phrase in phrases)]
            matches.append(ProfileMatch(profile, max(0.0, min(1.0, float(scores[index]))), tuple((phrases + singles)[:5])))
        return sorted(matches, key=lambda item: (-item.score, item.profile.type.value))

    def recommend(self, need: str) -> list[ProfileMatch]:
        return select_matches(self.rank(need), self.document.minimum_similarity, self.document.ambiguity_gap)


@lru_cache(maxsize=1)
def get_engine() -> RecommendationEngine:
    # Only the public-profile index is cached; needs/results never enter this cache.
    return RecommendationEngine(load_profiles())
