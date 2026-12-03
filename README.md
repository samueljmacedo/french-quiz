# 🇫🇷 French Quiz: flashcards por voz com ElevenLabs Agents

Um tutor de francês com quem você **conversa**. Você cadastra listas de palavras (francês → português),
e a agente de voz *Amélie* lê cada palavra com pronúncia francesa, ouve sua resposta e corrige.
O backend agenda as revisões com repetição espaçada (SM-2), então as palavras que você erra voltam mais cedo.


## Arquitetura

```
┌──────────────────────┐   voz (WebRTC)   ┌──────────────────────────┐
│  React + TypeScript  │◀────────────────▶│   ElevenLabs Agent       │
│  @elevenlabs/react   │                  │   (STT · LLM · TTS)      │
│                      │◀── client tool ──│  get_next_card()         │
│  client tools        │─── resultado ───▶│  submit_answer(id, resp) │
└─────────┬────────────┘                  └──────────────────────────┘
          │ REST /api
┌─────────▼────────────┐
│  FastAPI (Python)    │  decks · cards · correção · SM-2
│  SQLite (SQLModel)   │  gera o token de sessão (a API key fica só aqui)
└──────────────────────┘
```

**Fluxo de um card:**
1. O agente chama o client tool `get_next_card`. O navegador consulta `GET /api/study/{deck}/next`
   e devolve só a palavra em francês (a tradução nunca vai para o cliente antes da resposta).
2. O agente pergunta, ouve e chama `submit_answer(card_id, answer)`.
3. O backend corrige de forma determinística (ignora acentos, caixa e artigos, e tolera pequenos erros
   de transcrição), atualiza o SM-2 e devolve `correct`, `expected` e `example`.
4. O agente dá o feedback falado e a interface mostra o card certo/errado em tempo real.

**Decisões de design**
- **O LLM conduz a conversa; a regra de negócio fica no código.** A correção e o agendamento são
  testáveis e não dependem do modelo.
- **Segurança:** o agente é privado. O frontend pede ao backend um *conversation token* de uso único;
  a `ELEVENLABS_API_KEY` nunca chega ao navegador.
- **Parâmetros vindos do LLM são validados** no client tool e no backend.

## Estrutura

```
agent/      prompt do sistema e definição dos client tools (fonte da verdade do agente)
backend/    FastAPI + SQLModel + testes (pytest)
frontend/   React + Vite + TypeScript + @elevenlabs/react
```

## Como rodar

**Pré-requisitos:** Python 3.11+, Node 20+ e uma conta no [ElevenLabs](https://elevenlabs.io).

1. **Crie o agente** seguindo [`agent/README.md`](agent/README.md).
2. **Backend**
   ```bash
   cd backend
   python -m venv .venv
   # Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
   pip install -r requirements-dev.txt
   cp .env.example .env              # preencha ELEVENLABS_API_KEY e ELEVENLABS_AGENT_ID
   uvicorn app.main:app --reload     # http://localhost:8000/docs
   ```
   Na primeira execução é criado um deck de exemplo, "Francês básico".
3. **Frontend**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
4. Abra o navegador, permita o microfone e clique em **Começar a praticar**.


## Importando palavras

Cole no app, uma por linha:

```
bonjour = bom dia; olá
le fromage = queijo
peut-être - talvez
```

Separadores aceitos: `=`, ` - `, `->`, `→` ou TAB. Use `;` para traduções alternativas.

## Stack

Python · FastAPI · SQLModel · pytest · React 19 · TypeScript · Vite · ElevenLabs Agents (React SDK, client tools) · GitHub Actions
