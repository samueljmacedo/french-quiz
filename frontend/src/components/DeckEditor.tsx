import { useEffect, useState } from "react";
import { api } from "../api";
import type { Card, Deck } from "../types";

interface Props {
  deck: Deck;
  onChanged: () => void;
}

const PLACEHOLDER = `bonjour = bom dia; olá
le fromage = queijo
peut-être - talvez`;

export default function DeckEditor({ deck, onChanged }: Props) {
  const [cards, setCards] = useState<Card[]>([]);
  const [text, setText] = useState("");
  const [feedback, setFeedback] = useState<string | null>(null);

  useEffect(() => {
    void api.listCards(deck.id).then(setCards);
  }, [deck.id, deck.card_count, deck.due_count]);

  async function handleImport() {
    const result = await api.importCards(deck.id, text);
    setText("");
    setFeedback(
      `${result.imported} palavra(s) importada(s)` +
        (result.skipped_lines.length ? `; linhas ignoradas: ${result.skipped_lines.join(", ")}` : ""),
    );
    onChanged();
  }

  return (
    <section className="panel">
      <h2>Palavras de “{deck.name}”</h2>
      <p className="muted">
        Uma por linha: <code>francês = português</code>. Use <code>;</code> para traduções alternativas.
      </p>
      <textarea rows={5} value={text} onChange={(e) => setText(e.target.value)} placeholder={PLACEHOLDER} />
      <div className="row">
        <button onClick={handleImport} disabled={!text.trim()}>
          Importar
        </button>
        {feedback && <span className="muted">{feedback}</span>}
      </div>

      <table className="cards">
        <thead>
          <tr>
            <th>Francês</th>
            <th>Português</th>
            <th>Acertos</th>
          </tr>
        </thead>
        <tbody>
          {cards.map((card) => (
            <tr key={card.id}>
              <td>{card.front}</td>
              <td>{card.back}</td>
              <td>
                {card.correct}/{card.reviews}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
