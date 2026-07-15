"""
CodePath — AI Career & Interview Prep Assistant for CS Students
Backend: Flask + Groq (free-tier LLM API)

This server does three things:
1. Loads a "knowledge base" (markdown file) that can be edited without touching code
   -> satisfies the "configurable knowledge / instructions" requirement.
2. Does a lightweight keyword-based retrieval over that knowledge base to find the
   chunks most relevant to the user's question (a simple, explainable stand-in for
   full vector-embedding RAG — see README/SUBMISSION.md for the trade-off reasoning).
3. Sends the retrieved context + conversation history to Groq's free LLM API and
   returns the assistant's reply.
"""

import os
import re
import json
from flask import Flask, request, jsonify, render_template
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

KNOWLEDGE_PATH = os.path.join(os.path.dirname(__file__), "knowledge", "knowledge_base.md")

ASSISTANT_PERSONA = """You are CodePath, a friendly and encouraging AI assistant that helps \
Computer Science students prepare for internships and job interviews. You give practical, \
specific, and honest advice. Keep answers focused and not overly long unless the user asks \
for depth. If the provided CONTEXT below is relevant to the question, ground your answer in \
it. If the CONTEXT is not relevant, answer from general best practices and say so."""


def load_knowledge_chunks():
    """Split the knowledge base markdown into chunks by heading (##)."""
    if not os.path.exists(KNOWLEDGE_PATH):
        return []
    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
        text = f.read()
    raw_chunks = re.split(r"\n(?=## )", text)
    chunks = [c.strip() for c in raw_chunks if c.strip()]
    return chunks


def score_chunk(chunk, query_words):
    chunk_words = set(re.findall(r"[a-zA-Z']+", chunk.lower()))
    return len(chunk_words & query_words)


def retrieve_relevant_chunks(user_message, top_k=3):
    """Very lightweight keyword-overlap retrieval (no embeddings needed —
    keeps the project dependency-free and fast to run for anyone reviewing it)."""
    chunks = load_knowledge_chunks()
    if not chunks:
        return ""
    query_words = set(re.findall(r"[a-zA-Z']+", user_message.lower()))
    scored = sorted(chunks, key=lambda c: score_chunk(c, query_words), reverse=True)
    top = [c for c in scored[:top_k]]
    return "\n\n".join(top)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    messages = data.get("messages", [])  # full running conversation from the client

    if not messages:
        return jsonify({"error": "No messages provided"}), 400

    if not GROQ_API_KEY:
        return jsonify({
            "error": "Server is missing GROQ_API_KEY. Add it to a .env file — see README.md."
        }), 500

    last_user_message = messages[-1].get("content", "")
    context = retrieve_relevant_chunks(last_user_message)

    system_prompt = ASSISTANT_PERSONA
    if context:
        system_prompt += f"\n\nCONTEXT (from configurable knowledge base):\n{context}"

    payload_messages = [{"role": "system", "content": system_prompt}] + messages

    try:
        resp = requests.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            data=json.dumps({
                "model": GROQ_MODEL,
                "messages": payload_messages,
                "temperature": 0.6,
                "max_tokens": 600,
            }),
            timeout=30,
        )
        resp.raise_for_status()
        result = resp.json()
        reply = result["choices"][0]["message"]["content"]
        return jsonify({"reply": reply, "used_context": bool(context)})
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"LLM request failed: {str(e)}"}), 502


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
