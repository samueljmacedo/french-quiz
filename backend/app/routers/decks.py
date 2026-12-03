from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, func, select

from ..db import get_session
from ..importer import parse_word_list
from ..models import Card, CardCreate, CardRead, Deck, DeckCreate, DeckRead, ImportRequest, ImportResult, utcnow

router = APIRouter(prefix="/api/decks", tags=["decks"])


def _get_deck(session: Session, deck_id: int) -> Deck:
    deck = session.get(Deck, deck_id)
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck não encontrado")
    return deck


def _to_read(session: Session, deck: Deck) -> DeckRead:
    total = session.exec(select(func.count()).select_from(Card).where(Card.deck_id == deck.id)).one()
    due = session.exec(
        select(func.count()).select_from(Card).where(Card.deck_id == deck.id, Card.due_at <= utcnow())
    ).one()
    return DeckRead(**deck.model_dump(), card_count=total, due_count=due)


@router.get("", response_model=list[DeckRead])
def list_decks(session: Session = Depends(get_session)):
    return [_to_read(session, d) for d in session.exec(select(Deck).order_by(Deck.id)).all()]


@router.post("", response_model=DeckRead, status_code=201)
def create_deck(data: DeckCreate, session: Session = Depends(get_session)):
    deck = Deck.model_validate(data)
    session.add(deck)
    session.commit()
    session.refresh(deck)
    return _to_read(session, deck)


@router.get("/{deck_id}", response_model=DeckRead)
def get_deck(deck_id: int, session: Session = Depends(get_session)):
    return _to_read(session, _get_deck(session, deck_id))


@router.delete("/{deck_id}", status_code=204)
def delete_deck(deck_id: int, session: Session = Depends(get_session)):
    deck = _get_deck(session, deck_id)
    for card in session.exec(select(Card).where(Card.deck_id == deck_id)).all():
        session.delete(card)
    session.delete(deck)
    session.commit()


@router.get("/{deck_id}/cards", response_model=list[CardRead])
def list_cards(deck_id: int, session: Session = Depends(get_session)):
    _get_deck(session, deck_id)
    return session.exec(select(Card).where(Card.deck_id == deck_id).order_by(Card.id)).all()


@router.post("/{deck_id}/cards", response_model=CardRead, status_code=201)
def add_card(deck_id: int, data: CardCreate, session: Session = Depends(get_session)):
    _get_deck(session, deck_id)
    card = Card.model_validate(data, update={"deck_id": deck_id})
    session.add(card)
    session.commit()
    session.refresh(card)
    return card


@router.post("/{deck_id}/import", response_model=ImportResult)
def import_cards(deck_id: int, data: ImportRequest, session: Session = Depends(get_session)):
    """Importa uma lista colada (uma palavra por linha: `bonjour = olá`)."""
    _get_deck(session, deck_id)
    pairs, skipped = parse_word_list(data.text)
    for front, back in pairs:
        session.add(Card(deck_id=deck_id, front=front, back=back))
    session.commit()
    return ImportResult(imported=len(pairs), skipped_lines=skipped)


@router.delete("/{deck_id}/cards/{card_id}", status_code=204)
def delete_card(deck_id: int, card_id: int, session: Session = Depends(get_session)):
    card = session.get(Card, card_id)
    if card is None or card.deck_id != deck_id:
        raise HTTPException(status_code=404, detail="Card não encontrado")
    session.delete(card)
    session.commit()
