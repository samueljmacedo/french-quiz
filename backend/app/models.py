from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ---------- Deck ----------
class DeckBase(SQLModel):
    name: str = Field(min_length=1, max_length=100)
    source_lang: str = "fr"
    target_lang: str = "pt"


class Deck(DeckBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=utcnow)


class DeckCreate(DeckBase):
    pass


class DeckRead(DeckBase):
    id: int
    card_count: int = 0
    due_count: int = 0


# ---------- Card ----------
class CardBase(SQLModel):
    front: str = Field(min_length=1, description="Palavra em francês")
    back: str = Field(min_length=1, description="Tradução; alternativas separadas por ';'")
    example: str | None = None


class Card(CardBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    deck_id: int = Field(foreign_key="deck.id", index=True)
    # Estado da repetição espaçada (SM-2)
    ease: float = 2.5
    interval_days: int = 0
    repetitions: int = 0
    due_at: datetime = Field(default_factory=utcnow, index=True)
    # Estatísticas
    reviews: int = 0
    correct: int = 0


class CardCreate(CardBase):
    pass


class CardRead(CardBase):
    id: int
    deck_id: int
    ease: float
    interval_days: int
    repetitions: int
    due_at: datetime
    reviews: int
    correct: int


class ImportRequest(SQLModel):
    text: str


class ImportResult(SQLModel):
    imported: int
    skipped_lines: list[int]


# ---------- Estudo ----------
class NextCard(SQLModel):
    done: bool
    card_id: int | None = None
    front: str | None = None
    remaining_due: int = 0
    next_due_at: datetime | None = None


class AnswerRequest(SQLModel):
    card_id: int
    answer: str = ""


class AnswerResult(SQLModel):
    card_id: int
    correct: bool
    quality: int
    similarity: float
    expected: list[str]
    example: str | None = None
    next_due_at: datetime
