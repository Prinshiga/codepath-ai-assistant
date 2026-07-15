# Submission — AI Product Prototype Challenge
**Candidate:** Prinshiga Chandrasegaram
**Project:** CodePath — AI Career & Interview Prep Assistant for CS Students

---

## 1. Research Process & Findings

**Problem framing:** The brief allows any use case, so I picked one I understand deeply as a
CS undergraduate applying for internships myself — an assistant that helps students prepare
for technical and behavioral interviews. This let me write realistic, opinionated knowledge
content instead of generic filler.

**Tooling research:** The brief requires free/open-source tools only. I compared three free
LLM API options:

| Option | Free tier | Notes |
|---|---|---|
| **Groq** | Generous free tier, no card required | Extremely fast inference, OpenAI-compatible API — chosen |
| Hugging Face Inference API | Free but rate-limited, slower cold starts | Good backup option |
| OpenAI | Free trial credit only, expires | Risk of hitting a paywall mid-project — avoided |

I chose **Groq** running **Llama 3.1 8B Instant** because it's free indefinitely (not a trial),
fast enough for a responsive chat feel, and uses the same request format as OpenAI's API —
making the code easy for anyone reviewing it to understand.

**Architecture research:** For "configurable knowledge," full vector-embedding RAG (e.g.
FAISS + sentence-transformers) was considered but intentionally rejected for this scope —
see Design Decisions below for the reasoning.

---

## 2. Design & Architecture

```
┌─────────────────┐        HTTP (fetch)        ┌──────────────────────┐
│   Browser (UI)   │ ─────────────────────────▶ │   Flask Backend        │
│  index.html       │                             │   app.py                │
│  style.css         │ ◀───────────────────────── │                        │
│  script.js          │        JSON reply           │  1. Receives message   │
└─────────────────┘                             │  2. Retrieves relevant │
                                                  │     knowledge chunks   │
                                                  │  3. Builds system      │
                                                  │     prompt + history   │
                                                  │  4. Calls Groq API     │
                                                  └──────────┬────────────┘
                                                             │
                                                             ▼
                                          ┌──────────────────────────┐
                                          │  knowledge_base.md          │
                                          │  (editable, chunked by ##)  │
                                          └──────────────────────────┘
                                                             │
                                                             ▼
                                          ┌──────────────────────────┐
                                          │  Groq API (free tier)       │
                                          │  Llama 3.1 8B Instant       │
                                          └──────────────────────────┘
```

**Components:**
- **Frontend (browser):** Maintains the running conversation array client-side; sends the
  full history on every message so the backend stays stateless and simple.
- **Backend (Flask):** Single `/api/chat` route. Retrieves relevant knowledge, assembles the
  system prompt, forwards to Groq, returns the reply.
- **Knowledge base:** A markdown file split into sections by `##` headings — each is one
  retrievable unit. Editable independently of the code (satisfies "configurable knowledge").
- **LLM provider:** Groq, called over HTTPS using a standard OpenAI-compatible chat completion
  request.

---

## 3. Design Decisions

- **Keyword-overlap retrieval instead of vector embeddings.** With an 8-hour budget, adding
  `sentence-transformers` + a vector index (FAISS/Chroma) would cost significant setup time
  and a large dependency for a knowledge base of only 8 short sections. Keyword overlap scoring
  is transparent, has zero extra dependencies, and is accurate enough at this scale. **Trade-off:**
  it won't catch semantic matches with no shared words (e.g. "salary talk" vs "compensation
  discussion"). Noted as a future improvement below.

- **Stateless backend, client-held conversation history.** Simpler than server-side sessions
  for a prototype, and avoids needing a database. **Trade-off:** history is lost on page refresh
  — acceptable for a demo, not for production.

- **Text-based chat interface instead of a 3D avatar.** The brief explicitly allows this as a
  minimum-bar option. I chose to spend the saved time on making the chat experience itself
  polished (custom design, grounded answers, clean UX) rather than a rougher 3D integration.

- **Groq over other free APIs.** Chosen for reliability (no trial-credit expiry) and speed,
  which matters for a good chat UX.

---

## 4. Implementation Process

1. Chose the use case and defined the assistant's persona and scope.
2. Wrote the knowledge base content (`knowledge_base.md`) first, since it drives what the
   assistant should be good at answering.
3. Built the Flask backend: knowledge chunking → keyword retrieval → prompt assembly → Groq
   API call → JSON response.
4. Designed and built the frontend: a dark, developer-toned UI with a git-commit-graph-style
   message thread (fitting the CS audience and the "CodePath" name).
5. Wired frontend to backend via `fetch`, maintaining conversation state client-side.
6. Tested locally: verified the server boots, serves the UI, and the `/api/chat` endpoint
   correctly handles both successful calls and missing-API-key errors.
7. Wrote documentation (this file + README).

---

## 5. Technologies & Platforms Used

- Python 3.12
- Flask 3.0.3
- Groq API (free tier) — model: `llama-3.1-8b-instant`
- HTML5 / CSS3 / vanilla JavaScript (ES6+)
- Google Fonts (Space Grotesk, Inter, JetBrains Mono) — free, no license cost
- python-dotenv, requests (Python libraries)

---

## 6. Working Prototype

Run locally following `README.md` (Setup Instructions). If deployed, replace this line with
the live URL: `[ADD DEPLOYMENT URL HERE IF APPLICABLE]`

Screenshots: `[ADD SCREENSHOTS HERE — see note in chat/README]`

---

## 7. Source Code

Provided as a ZIP alongside this document. (Optionally push to a public GitHub repo and link
it here instead — recommended, as recruiters generally prefer a repo link over a ZIP.)

---

## 8. README with Setup Instructions

See `README.md` in the project root for full setup, run, and customization instructions.

---

## 9. Other Notes (Limitations & Future Improvements)

- **Retrieval quality:** Would upgrade to embedding-based retrieval (e.g. free
  `sentence-transformers` model + FAISS) if the knowledge base grew larger or more varied
  in phrasing.
- **No persistent history:** Conversations reset on page refresh. Would add lightweight
  server-side session storage (or browser localStorage) next.
- **No 3D avatar:** Out of scope for the time budget; the brief explicitly allows a text-based
  interface as the minimum bar.
- **No authentication:** Not needed for a single-user prototype, but would be required before
  any real deployment.
- **Testing:** Manual testing only, given the time constraint. Would add automated tests for
  the retrieval function and the `/api/chat` route next.
