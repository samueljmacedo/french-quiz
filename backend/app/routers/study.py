"""Endpoints chamados pelos client tools do agente (via frontend)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, func, select

from .. import srs
from ..db import get_session
from ..grading import grade
from ..models import AnswerRequest, AnswerResult, Card, Deck, NextCard, utcnow

router = APIRouter(prefix="/api/study", tags=["study"])


@router.get("/{deck_id}/next", response_model=NextCard)
def next_card(deck_id: int, session: Session = Depends(get_session)):
    if session.get(Deck, deck_id) is None:
        raise HTTPException(status_code=404, detail="Deck não encontrado")

    now = utcnow()
    due_filter = (Card.deck_id == deck_id, Card.due_at <= now)
    card = session.exec(select(Card).where(*due_filter).order_by(Card.due_at, Card.id)).first()
    if card is None:
        upcoming = session.exec(select(func.min(Card.due_at)).where(Card.deck_id == deck_id)).one()
        return NextCard(done=True, next_due_at=upcoming)

    remaining = session.exec(select(func.count()).select_from(Card).where(*due_filter)).one()
    return NextCard(done=False, card_id=card.id, front=card.front, remaining_due=remaining - 1)


@router.post("/answer", response_model=AnswerResult)
def submit_answer(data: AnswerRequest, session: Session = Depends(get_session)):
    card = session.get(Card, data.card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card não encontrado")

    result = grade(data.answer, card.back)
    state = srs.review(srs.SrsState(card.ease, card.interval_days, card.repetitions), result.quality)
    now = utcnow()

    card.ease, card.interval_days, card.repetitions = state.ease, state.interval_days, state.repetitions
    card.due_at = srs.next_due(now, state)
    card.reviews += 1
    card.correct += int(result.correct)
    session.add(card)
    session.commit()

    return AnswerResult(
        card_id=card.id,
        correct=result.correct,
        quality=result.quality,
        similarity=result.similarity,
        expected=result.expected,
        example=card.example,
        next_due_at=card.due_at,
    )
