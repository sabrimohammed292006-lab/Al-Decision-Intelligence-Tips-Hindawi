import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

def env_path(name: str, default: str) -> Path:
    value = Path(os.getenv(name, default))
    return value if value.is_absolute() else ROOT_DIR / value

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen38-local:latest")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text:latest")
DATABASE_PATH = env_path("DATABASE_PATH", "data/decisions.db")
KNOWLEDGE_DIR = env_path("KNOWLEDGE_DIR", "data/knowledge")
VECTOR_STORE_DIR = env_path("VECTOR_STORE_DIR", "data/vector_store")
RETRIEVAL_K = int(os.getenv("RETRIEVAL_K", "4"))

for directory in (DATABASE_PATH.parent, KNOWLEDGE_DIR, VECTOR_STORE_DIR):
    directory.mkdir(parents=True, exist_ok=True)
