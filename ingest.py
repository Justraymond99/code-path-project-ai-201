"""Load and clean raw documents from the documents/ folder."""
import re
from pathlib import Path

from config import DOCUMENTS_DIR


def clean_text(text: str) -> str:
    """Remove boilerplate artifacts and normalize whitespace."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&amp;", "&").replace("&#39;", "'").replace("&nbsp;", " ")
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_documents(documents_dir: Path = DOCUMENTS_DIR) -> list[dict]:
    """Load all .txt files; return list of {source, text} dicts."""
    documents = []
    for path in sorted(documents_dir.glob("*.txt")):
        raw = path.read_text(encoding="utf-8")
        cleaned = clean_text(raw)
        if cleaned:
            documents.append({"source": path.name, "text": cleaned})
    return documents


if __name__ == "__main__":
    docs = load_documents()
    print(f"Loaded {len(docs)} documents")
    if docs:
        print(f"Sample source: {docs[0]['source']}")
        print(docs[0]["text"][:300], "...")
