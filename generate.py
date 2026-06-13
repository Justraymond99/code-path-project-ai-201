"""Grounded answer generation via Groq."""
from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

SYSTEM_PROMPT = """You are The Unofficial Guide — a campus knowledge assistant.

Rules:
1. Answer ONLY using the provided document excerpts. Do not use outside knowledge.
2. If the excerpts do not contain enough information, say: "I don't have enough information on that in my documents."
3. Be specific and cite which source file(s) support your answer inline, e.g. (source: rmp_prof_smith_cs101.txt).
4. Do not invent professors, policies, grades, or dates not present in the excerpts.
5. Keep answers concise (2-5 sentences) unless the question requires a list."""


def format_context(chunks: list[dict]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(
            f"[Excerpt {i} | source: {chunk['source']} | chunk {chunk['chunk_index']}]\n"
            f"{chunk['text']}"
        )
    return "\n\n".join(parts)


def generate_answer(question: str, chunks: list[dict]) -> str:
    if not GROQ_API_KEY or GROQ_API_KEY == "your_key_here":
        raise ValueError(
            "GROQ_API_KEY not set. Copy .env.example to .env and add your key from console.groq.com"
        )

    client = Groq(api_key=GROQ_API_KEY)
    context = format_context(chunks)

    user_message = f"""Document excerpts:
{context}

Question: {question}

Answer using only the excerpts above."""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.2,
        max_tokens=512,
    )
    return response.choices[0].message.content.strip()
