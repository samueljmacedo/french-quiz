import type { AnswerResult, Card, Deck, NextCard } from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Erro ${response.status}`);
  }
  return (response.status === 204 ? undefined : await response.json()) as T;
}

export const api = {
  listDecks: () => request<Deck[]>("/api/decks"),
  createDeck: (name: string) => request<Deck>("/api/decks", { method: "POST", body: JSON.stringify({ name }) }),
  deleteDeck: (id: number) => request<void>(`/api/decks/${id}`, { method: "DELETE" }),
  listCards: (deckId: number) => request<Card[]>(`/api/decks/${deckId}/cards`),
  importCards: (deckId: number, text: string) =>
    request<{ imported: number; skipped_lines: number[] }>(`/api/decks/${deckId}/import`, {
      method: "POST",
      body: JSON.stringify({ text }),
    }),
  nextCard: (deckId: number) => request<NextCard>(`/api/study/${deckId}/next`),
  submitAnswer: (cardId: number, answer: string) =>
    request<AnswerResult>("/api/study/answer", {
      method: "POST",
      body: JSON.stringify({ card_id: cardId, answer }),
    }),
  conversationToken: () => request<{ token: string }>("/api/session/token"),
};
