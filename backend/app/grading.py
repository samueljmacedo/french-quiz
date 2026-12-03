"""Correção das respostas faladas.

A transcrição de voz raramente é perfeita, então a comparação ignora acentos,
caixa, pontuação e artigos iniciais, e aceita pequenas diferenças (fuzzy match).
"""
import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher

PT_ARTICLES = {"o", "a", "os", "as", "um", "uma", "uns", "umas"}
ACCEPT_THRESHOLD = 0.8
CLOSE_THRESHOLD = 0.6


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    words = re.sub(r"[^\w\s]", " ", text).split()
    if len(words) > 1 and words[0] in PT_ARTICLES:
        words = words[1:]
    return " ".join(words)


def accepted_answers(back: str) -> list[str]:
    return [a.strip() for a in re.split(r"[;/|]", back) if a.strip()]


@dataclass(frozen=True)
class GradeResult:
    correct: bool
    quality: int  # 0-5, alimenta o SM-2
    similarity: float
    expected: list[str]


def grade(answer: str, back: str) -> GradeResult:
    expected = accepted_answers(back)
    norm = normalize(answer)
    best = 0.0
    if norm:
        best = max((SequenceMatcher(None, norm, normalize(e)).ratio() for e in expected), default=0.0)

    if best == 1.0:
        quality = 5
    elif best >= ACCEPT_THRESHOLD:
        quality = 4
    elif best >= CLOSE_THRESHOLD:
        quality = 2
    else:
        quality = 1 if norm else 0

    return GradeResult(correct=best >= ACCEPT_THRESHOLD, quality=quality, similarity=round(best, 2), expected=expected)
