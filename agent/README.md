# Configuração do agente (ElevenLabs)

## Passo a passo na dashboard

1. Acesse <https://elevenlabs.io/app/agents> e crie um agente em branco.
2. **Idioma do agente:** Português (Brasil). Escolha um modelo de voz multilíngue, para que ele pronuncie
   bem as palavras em francês.
3. **First message:** `Salut ! Eu sou a Amélie. Vamos praticar francês? Diga "vamos" quando estiver pronto.`
4. **System prompt:** cole o conteúdo de [`system-prompt.md`](system-prompt.md).
   O `{{deck_name}}` é uma *dynamic variable* enviada pelo frontend ao iniciar a sessão.
5. **Tools → Add tool → Client tool**: crie as duas ferramentas de [`tools.json`](tools.json)
   (`get_next_card` e `submit_answer`), com os mesmos nomes e parâmetros, marcando **Wait for response**.
6. **Security:** ative autenticação (agente privado). O backend gera um token por sessão,
   então a API key nunca chega ao navegador.
7. Copie o **Agent ID** para `backend/.env`.

## Por que client tools?

O agente não conhece os flashcards. Quando precisa de uma palavra, ele chama `get_next_card`; o
navegador executa a função, que consulta o backend, e devolve o resultado ao agente. A correção
(`submit_answer`) também é feita no backend, de forma determinística, e alimenta o algoritmo de
repetição espaçada (SM-2). O LLM conduz a conversa; a regra de negócio fica no código.
