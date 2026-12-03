import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import type { Deck } from "./types";
import DeckList from "./components/DeckList";
import DeckEditor from "./components/DeckEditor";
import StudySession from "./components/StudySession";

export default function App() {
  const [decks, setDecks] = useState<Deck[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const list = await api.listDecks();
      setDecks(list);
      setSelectedId((current) => current ?? list[0]?.id ?? null);
      setError(null);
    } catch (e) {
      setError(`Não consegui falar com o backend: ${(e as Error).message}`);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const selected = decks.find((d) => d.id === selectedId) ?? null;

  return (
    <div className="layout">
      <header className="header">
        <h1>🇫🇷 French Quiz</h1>
        <p>Flashcards de francês → português por voz, com um agente ElevenLabs.</p>
      </header>

      {error && <div className="alert">{error}</div>}

      <aside className="sidebar">
        <DeckList decks={decks} selectedId={selectedId} onSelect={setSelectedId} onChanged={refresh} />
      </aside>

      <main className="main">
        {selected ? (
          <>
            <StudySession deck={selected} onProgress={refresh} />
            <DeckEditor deck={selected} onChanged={refresh} />
          </>
        ) : (
          <p className="muted">Crie um deck para começar.</p>
        )}
      </main>
    </div>
  );
}
