# CodePath — AI Career & Interview Prep Assistant

A text-based AI assistant that helps Computer Science students prepare for internship and
job interviews: resume feedback, technical topic explanations, behavioral interview coaching,
and application strategy — all grounded in an editable knowledge base.

Built for the AI Product Prototype Challenge.

## Features

- Natural, free-flowing conversation powered by a free LLM (Groq / Llama 3)
- Configurable knowledge base (`knowledge/knowledge_base.md`) — edit the file, no code changes
- Lightweight retrieval that grounds answers in the relevant knowledge section
- Clean chat interface with session reset
- Zero paid services — everything runs on free tiers

## Tech Stack

- **Backend:** Python 3, Flask
- **LLM:** Groq API (free tier) — `llama-3.1-8b-instant`
- **Frontend:** Vanilla HTML/CSS/JS (no build step, no framework)
- **Knowledge storage:** Plain Markdown file, chunked and retrieved by keyword overlap

## Setup Instructions

### 1. Get a free Groq API key
Go to [console.groq.com/keys](https://console.groq.com/keys), sign up (no credit card),
and create an API key.

### 2. Clone / unzip the project, then install dependencies
```bash
cd codepath
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure your API key
```bash
cp .env.example .env
```
Open `.env` and paste your key:
```
GROQ_API_KEY=your_actual_key_here
```

### 4. Run the app
```bash
python3 app.py
```
Open **http://localhost:5000** in your browser.

### 5. (Optional) Customize the knowledge base
Edit `knowledge/knowledge_base.md` — add or change `##` sections. The assistant will start
using the new content immediately on the next message (no restart needed).

## Project Structure
```
codepath/
├── app.py                      # Flask backend + retrieval + Groq API calls
├── requirements.txt
├── .env.example
├── knowledge/
│   └── knowledge_base.md       # Editable knowledge source
├── templates/
│   └── index.html              # Chat UI markup
└── static/
    ├── style.css                # Design (dark theme, commit-graph chat thread)
    └── script.js                 # Frontend logic (state, fetch calls, rendering)
```

## Deploying it live (optional)
This runs anywhere Python is supported. For a free public URL:
- **Render.com** (free web service tier) — connect the GitHub repo, set `GROQ_API_KEY` as
  an environment variable, start command `python app.py`
- **Hugging Face Spaces** (free, supports Flask via Docker/Gradio SDK)

If not deployed, this README + screenshots in `SUBMISSION.md` demonstrate the working app.

## Limitations & Future Improvements
See `SUBMISSION.md` → "Other Notes" section.
