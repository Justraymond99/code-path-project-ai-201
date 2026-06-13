"""Shared configuration for The Unofficial Guide RAG pipeline."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = BASE_DIR / "documents"
CHROMA_DIR = BASE_DIR / "chroma_db"
CHUNKS_CACHE = BASE_DIR / "chunks.json"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
COLLECTION_NAME = "unofficial_guide"
TOP_K = 5

CHUNK_SIZE = 400
CHUNK_OVERLAP = 80

GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
