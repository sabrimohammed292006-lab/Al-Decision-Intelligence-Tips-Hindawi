import requests
from .config import OLLAMA_BASE_URL, OLLAMA_MODEL

class OllamaError(RuntimeError):
    pass

def check_ollama():
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        response.raise_for_status()
        models = [m.get("name", "") for m in response.json().get("models", [])]
        return {"ok": True, "model": OLLAMA_MODEL, "model_available": OLLAMA_MODEL in models, "models": models}
    except requests.RequestException as exc:
        return {"ok": False, "model": OLLAMA_MODEL, "model_available": False, "error": str(exc)}

def generate(prompt: str) -> str:
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "options": {"temperature": 0.2}
            },
            timeout=300
        )
        response.raise_for_status()
        data = response.json()
        content = data.get("message", {}).get("content", "")
        if not content:
            raise OllamaError("Ollama returned an empty response.")
        return content
    except requests.RequestException as exc:
        raise OllamaError(
            f"تعذر الاتصال بـ Ollama على {OLLAMA_BASE_URL}. "
            "تأكد أن Ollama يعمل وأن الموديل مثبت. التفاصيل: " + str(exc)
        ) from exc
