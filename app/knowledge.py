from pathlib import Path
from typing import List
import requests
from langchain_core.embeddings import Embeddings
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from .config import (
    KNOWLEDGE_DIR, VECTOR_STORE_DIR, OLLAMA_BASE_URL,
    EMBEDDING_MODEL, RETRIEVAL_K
)

_vector_store = None
_embeddings = None


class OllamaEmbeddings(Embeddings):
    """LangChain-compatible embeddings using Ollama's local /api/embed endpoint."""

    def __init__(self, model: str):
        self.model = model
        self.url = f"{OLLAMA_BASE_URL}/api/embed"

    def _embed(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        try:
            response = requests.post(
                self.url,
                json={"model": self.model, "input": texts},
                timeout=180,
            )
            response.raise_for_status()
            vectors = response.json().get("embeddings", [])
            if len(vectors) != len(texts):
                raise RuntimeError(
                    "Ollama returned an unexpected number of embedding vectors."
                )
            if any(not isinstance(v, list) or not v for v in vectors):
                raise RuntimeError("Ollama returned an empty embedding vector.")
            return vectors
        except requests.RequestException as exc:
            raise RuntimeError(
                f"تعذر إنشاء embeddings باستخدام Ollama model "
                f"'{self.model}'. تأكد أن Ollama يعمل وأن الموديل مثبت. "
                f"التفاصيل: {exc}"
            ) from exc

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self._embed(texts)

    def embed_query(self, text: str) -> List[float]:
        vectors = self._embed([text])
        return vectors[0]


def get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = OllamaEmbeddings(EMBEDDING_MODEL)
    return _embeddings


def load_vector_store():
    global _vector_store
    if _vector_store is not None:
        return _vector_store
    index_file = VECTOR_STORE_DIR / "index.faiss"
    if index_file.exists():
        _vector_store = FAISS.load_local(
            str(VECTOR_STORE_DIR),
            get_embeddings(),
            allow_dangerous_deserialization=True,
        )
    return _vector_store


def ingest_file(path: Path) -> int:
    global _vector_store
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        docs = PyPDFLoader(str(path)).load()
    elif suffix in {".txt", ".md"}:
        docs = TextLoader(str(path), encoding="utf-8").load()
    else:
        raise ValueError("نوع الملف غير مدعوم. ارفع PDF أو TXT أو MD.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=850, chunk_overlap=120
    )
    chunks = splitter.split_documents(docs)
    chunks = [d for d in chunks if d.page_content.strip()]
    if not chunks:
        raise ValueError("لم يتم العثور على نص قابل للاستخراج داخل الملف.")

    embeddings = get_embeddings()
    if load_vector_store() is None:
        _vector_store = FAISS.from_documents(chunks, embeddings)
    else:
        _vector_store.add_documents(chunks)
    _vector_store.save_local(str(VECTOR_STORE_DIR))
    return len(chunks)


def retrieve_context(question: str) -> List[str]:
    store = load_vector_store()
    if store is None:
        return []
    docs = store.similarity_search(question, k=RETRIEVAL_K)
    return [
        f"[المصدر: {d.metadata.get('source', 'ملف معرفة')}, "
        f"الصفحة: {d.metadata.get('page', 'غير محددة')}]\\n{d.page_content}"
        for d in docs
    ]
