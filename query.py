"""End-to-end RAG query: retrieve then generate."""
from pathlib import Path

from config import CHROMA_DIR
from generate import generate_answer
from retrieve import retrieve


def ask(question: str, top_k: int = 5) -> dict:
    """Return grounded answer, sources, and retrieved chunks."""
    if not Path(CHROMA_DIR).exists():
        raise FileNotFoundError(
            "Vector index not found. Run: python build_index.py"
        )

    chunks = retrieve(question, top_k=top_k)
    answer = generate_answer(question, chunks)
    sources = sorted({c["source"] for c in chunks})

    return {
        "answer": answer,
        "sources": sources,
        "chunks": chunks,
    }


if __name__ == "__main__":
    result = ask("Are Professor Smith's CS101 finals curved?")
    print("Answer:", result["answer"])
    print("Sources:", result["sources"])
