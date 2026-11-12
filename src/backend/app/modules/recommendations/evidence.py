"""Conservative lexical evidence and local negation; not general language understanding."""
import re
from dataclasses import dataclass

from ...core.text import fold
from .profiles import ProfileDocument

CONNECTORS = r'(?:\s+(?:de|da|do|das|dos|em|na|no|nas|nos|o|a|os|as|um|uma|meu|minha))*\s+'
SPLIT = re.compile(r'[,;.!?\n]+|\s+(?:e|ou|mas|porem|contudo|entretanto)\s+')
NEGATION = re.compile(r'\b(?:nao|nunca|jamais|nem|dispenso|recuso|sem)\b')


def phrase_pattern(phrase: str):
    return re.compile(r'(?<!\w)' + CONNECTORS.join(re.escape(word) for word in fold(phrase).split()) + r'(?!\w)')


@dataclass(frozen=True)
class Evidence:
    term: str
    clause: str


class EvidenceMatcher:
    def __init__(self, document: ProfileDocument, normalize):
        self.document = document
        self.normalize = normalize

    def clauses(self, need: str) -> list[str]:
        text = fold(need.replace('\n',';'))
        # These constructions express lack/obstacles, not refusal of the service.
        text = re.sub(r'\bnao (?:so|apenas|somente)\b', '', text)
        text = re.sub(r'\bnao sei(?:\s+(?:como|onde))?\b|\bnao consigo\b|\bnao consegui\b|\bnunca fiz\b', '', text)
        text = re.sub(r'\bnao recebo\b', '', text)
        def missing(match):
            subject = match.group(1)
            return 'cadastro unico' if subject == 'cadastro unico' else 'sem ' + subject
        text = re.sub(r'\bnao (?:tenho|possuo) (?:um |uma )?(teto|moradia|renda|cadastro unico)\b', missing, text)
        return [self.normalize(clause.strip()) for clause in SPLIT.split(text) if clause.strip()]

    def match(self, need: str) -> dict[str, list[Evidence]]:
        clauses = self.clauses(need)
        result = {profile.type.value: [] for profile in self.document.profiles}
        for profile in self.document.profiles:
            for clause in clauses:
                if any(phrase_pattern(term).search(clause) for term in profile.excluded_contexts):
                    continue
                for term in profile.evidence_terms:
                    canonical = self.normalize(term)
                    for match in phrase_pattern(canonical).finditer(clause):
                        prefix = clause[:match.start()]
                        if NEGATION.search(prefix):
                            continue
                        # 'sem renda' is itself positive evidence of a circumstance.
                        result[profile.type.value].append(Evidence(term, clause))
        return result
