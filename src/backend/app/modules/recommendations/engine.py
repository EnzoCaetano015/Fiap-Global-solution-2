"""Hybrid evidence gating and clause-level TF-IDF; never learns from citizen queries."""
import re
from dataclasses import dataclass
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ...core.text import fold
from .evidence import EvidenceMatcher
from .profiles import ProfileDocument, ServiceProfile, load_profiles


@dataclass(frozen=True)
class ProfileMatch:
    profile: ServiceProfile
    score: float
    matched_terms: tuple[str, ...]


def select_matches(ranked: list[ProfileMatch], minimum: float) -> list[ProfileMatch]:
    # Independent positive evidence can support several types regardless of score gaps.
    return [match for match in ranked if match.matched_terms and match.score >= minimum]


class RecommendationEngine:
    def __init__(self, document: ProfileDocument):
        self.document = document
        self.aliases = sorted(((fold(alias), fold(target)) for alias, target in document.synonyms.items()),
                              key=lambda row: (-len(row[0]), row[0]))
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents='unicode',
                                          stop_words=[fold(word) for word in document.stop_words], sublinear_tf=True)
        corpus = [self.normalize(' '.join([profile.title, profile.description, *profile.keywords, *profile.evidence_terms]))
                  for profile in document.profiles]
        self.matrix = self.vectorizer.fit_transform(corpus)
        self.features = self.vectorizer.get_feature_names_out()
        self.matcher = EvidenceMatcher(document, self.normalize)

    def normalize(self, text: str) -> str:
        text = fold(text)
        for alias, target in self.aliases:
            if alias != target:
                text = re.sub(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', target, text)
        return text

    def rank(self, need: str) -> list[ProfileMatch]:
        evidence = self.matcher.match(need)
        matches = []
        for index, profile in enumerate(self.document.profiles):
            supported = evidence[profile.type.value]
            clauses = list(dict.fromkeys(item.clause for item in supported))
            score = 0.0
            if clauses:
                queries = self.vectorizer.transform(clauses)
                score = float(cosine_similarity(queries, self.matrix[index]).max())
            terms = list(dict.fromkeys(item.term for item in supported))
            # Prefer explicit phrases over redundant component words.
            terms = [term for term in terms if not any(term != other and (' ' + fold(term) + ' ') in (' ' + fold(other) + ' ') for other in terms)]
            matches.append(ProfileMatch(profile, max(0.0, min(1.0, score)), tuple(terms[:6])))
        return sorted(matches, key=lambda item: (-item.score, item.profile.type.value))

    def recommend(self, need: str) -> list[ProfileMatch]:
        return select_matches(self.rank(need), self.document.minimum_similarity)


@lru_cache(maxsize=1)
def get_engine() -> RecommendationEngine:
    return RecommendationEngine(load_profiles())
