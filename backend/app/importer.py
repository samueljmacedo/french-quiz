"""Converte uma lista colada pelo usuário em pares (francês, português).

Formatos aceitos por linha:  bonjour = olá   |   merci - obrigado   |   chat<TAB>gato
Linhas vazias e começando com # são ignoradas. Alternativas: "salut = oi; olá".
"""
import re

_SEPARATOR = re.compile(r"\s*(?:=|\t|→|->|\s-\s)\s*")


def parse_word_list(text: str) -> tuple[list[tuple[str, str]], list[int]]:
    pairs: list[tuple[str, str]] = []
    skipped: list[int] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = _SEPARATOR.split(line, maxsplit=1)
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            skipped.append(number)
            continue
        pairs.append((parts[0].strip(), parts[1].strip()))
    return pairs, skipped
