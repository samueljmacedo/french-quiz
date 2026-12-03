"""Repetição espaçada com o algoritmo SM-2 (o mesmo usado como base pelo Anki).

Funções puras: recebem o estado atual e a nota da resposta, devolvem o novo estado.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

MIN_EASE = 1.3
RELEARN_DELAY = timedelta(minutes=1)


@dataclass(frozen=True)
class SrsState:
    ease: float = 2.5
    interval_days: int = 0
    repetitions: int = 0


def review(state: SrsState, quality: int) -> SrsState:
    """Aplica uma revisão. `quality` vai de 0 (não lembrou) a 5 (perfeito)."""
    if not 0 <= quality <= 5:
        raise ValueError("quality deve estar entre 0 e 5")

    if quality < 3:
        repetitions, interval = 0, 0
    else:
        repetitions = state.repetitions + 1
        if repetitions == 1:
            interval = 1
        elif repetitions == 2:
            interval = 6
        else:
            interval = round(state.interval_days * state.ease)

    ease = state.ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    return SrsState(ease=round(max(MIN_EASE, ease), 2), interval_days=interval, repetitions=repetitions)


def next_due(now: datetime, state: SrsState) -> datetime:
    """Errou (intervalo 0): volta em 1 minuto, ainda na mesma sessão."""
    if state.interval_days == 0:
        return now + RELEARN_DELAY
    return now + timedelta(days=state.interval_days)
