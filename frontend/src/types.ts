export interface Deck {
  id: number;
  name: string;
  source_lang: string;
  target_lang: string;
  card_count: number;
  due_count: number;
}

export interface Card {
  id: number;
  deck_id: number;
  front: string;
  back: string;
  example: string | null;
  reviews: number;
  correct: number;
  due_at: string;
}

export interface NextCard {
  done: boolean;
  card_id: number | null;
  front: string | null;
  remaining_due: number;
  next_due_at: string | null;
}

export interface AnswerResult {
  card_id: number;
  correct: boolean;
  quality: number;
  similarity: number;
  expected: string[];
  example: string | null;
  next_due_at: string;
}
