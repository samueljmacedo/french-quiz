import { useState, type FormEvent } from "react";
import { api } from "../api";
import type { Deck } from "../types";

interface Props {
  decks: Deck[];
  selectedId: number | null;
  onSelect: (id: number) => void;
  onChanged: () => void;
}

export default function DeckList({ decks, selectedId, onSelect, onChanged }: Props) {
  const [name, setName] = useState("");

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    if (!name.trim()) return;
    const deck = await api.createDeck(name.trim());
    setName("");
    onChanged();
    onSelect(deck.id);
  }

  return (
    <section>
      <h2>Decks</h2>
      <ul className="deck-list">
        {decks.map((deck) => (
          <li key={deck.id}>
            <button className={deck.id === selectedId ? "deck active" : "deck"} onClick={() => onSelect(deck.id)}>
              <span>{deck.name}</span>
              <small>
                {deck.due_count} para revisar · {deck.card_count} cards
              </small>
            </button>
          </li>
        ))}
      </ul>
      <form onSubmit={handleCreate} className="inline-form">
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Novo deck…" />
        <button type="submit">Criar</button>
      </form>
    </section>
  );
}
