import { useState } from "react";
import { useConversation, useConversationClientTool } from "@elevenlabs/react";
import { api } from "../api";
import type { AnswerResult, Deck, NextCard } from "../types";

interface Props {
  deck: Deck;
  onProgress: () => void;
}

interface TranscriptLine {
  id: number;
  role: "user" | "agent";
  text: string;
}

export default function StudySession({ deck, onProgress }: Props) {
  const [card, setCard] = useState<NextCard | null>(null);
  const [lastResult, setLastResult] = useState<AnswerResult | null>(null);
  const [transcript, setTranscript] = useState<TranscriptLine[]>([]);
  const [error, setError] = useState<string | null>(null);

  const conversation = useConversation({
    onMessage: ({ message, source, event_id }) =>
      setTranscript((lines) => [
        ...lines,
        {
          id: event_id,
          role: source === "user" ? "user" : "agent",
          text: message
        }
      ]),
    onError: (message) => setError(String(message)),
    onDisconnect: () => onProgress(),
  });

  // O agente chama estas funções; elas rodam aqui no navegador e consultam o backend.
  // O valor retornado (string JSON) volta para o contexto do agente.
  // Os nomes precisam ser iguais aos configurados no agente (agent/tools.json).
  useConversationClientTool("get_next_card", async () => {
    const next = await api.nextCard(deck.id);
    setCard(next);
    setLastResult(null);
    return JSON.stringify(next);
  });

  useConversationClientTool("submit_answer", async (params) => {
    // Os parâmetros vêm do LLM: valide antes de usar.
    const cardId = Number(params.card_id);
    if (!Number.isInteger(cardId)) return JSON.stringify({ error: "card_id inválido" });
    const result = await api.submitAnswer(cardId, typeof params.answer === "string" ? params.answer : "");
    setLastResult(result);
    onProgress();
    return JSON.stringify(result);
  });

  async function start() {
    setError(null);
    setTranscript([]);
    setCard(null);
    setLastResult(null);
    try {
      await navigator.mediaDevices.getUserMedia({ audio: true });
      const { token } = await api.conversationToken();
      conversation.startSession({
        conversationToken: token,
        dynamicVariables: { deck_name: deck.name },
      });
    } catch (e) {
      setError((e as Error).message);
    }
  }

  const connected = conversation.status === "connected";
  const busy = conversation.status === "connecting";

  return (
    <section className="panel study">
      <div className="row space-between">
        <h2>Sessão de estudo</h2>
        <span className={`status ${conversation.status}`}>
          {connected
            ? conversation.isSpeaking
              ? "🗣️ Amélie falando"
              : "👂 Ouvindo você"
            : busy
              ? "Conectando…"
              : "Desconectado"}
        </span>
      </div>

      <div className={`flashcard ${lastResult ? (lastResult.correct ? "right" : "wrong") : ""}`}>
        {card?.done ? (
          <p className="front">🎉 Tudo revisado!</p>
        ) : card?.front ? (
          <>
            <p className="front">{card.front}</p>
            {lastResult && (
              <p className="back">
                {lastResult.correct ? "✅" : "❌"} {lastResult.expected.join(" / ")}
                {lastResult.example && <em>{lastResult.example}</em>}
              </p>
            )}
            <small className="muted">{card.remaining_due} restante(s) depois desta</small>
          </>
        ) : (
          <p className="muted">
            {deck.due_count > 0 ? `${deck.due_count} palavra(s) para revisar.` : "Nada para revisar agora."}
          </p>
        )}
      </div>

      <div className="row">
        {connected ? (
          <button className="danger" onClick={() => conversation.endSession()}>
            Encerrar
          </button>
        ) : (
          <button className="primary" onClick={start} disabled={busy}>
            {busy ? "Conectando…" : "🎙️ Começar a praticar"}
          </button>
        )}
      </div>

      {error && <div className="alert">{error}</div>}

      {transcript.length > 0 && (
        <ol className="transcript">
          {transcript.map((line) => (
            <li key={`${line.role}-${line.id}`} className={line.role}>
              {line.text}
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
