from pathlib import Path
from uuid import uuid4
import shutil

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import ROOT_DIR, KNOWLEDGE_DIR
from .database import init_db, create_decision, list_decisions, get_decision, save_analysis, delete_decision
from .schemas import DecisionCreate
from .ollama_client import check_ollama
from .knowledge import ingest_file
from .decision_engine import analyze_decision

app = FastAPI(
    title="AI Decision Intelligence Platform",
    description="A student-focused decision analysis platform powered by local Ollama and RAG.",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def home():
    return FileResponse(ROOT_DIR / "app" / "static" / "index.html")

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "ollama": check_ollama(),
        "knowledge_files": len([p for p in KNOWLEDGE_DIR.iterdir() if p.is_file()])
    }

@app.get("/api/decisions")
def get_decisions():
    return list_decisions()

@app.post("/api/decisions")
def add_decision(payload: DecisionCreate):
    return create_decision(payload.model_dump())

@app.get("/api/decisions/{decision_id}")
def decision_detail(decision_id: str):
    decision = get_decision(decision_id)
    if not decision:
        raise HTTPException(status_code=404, detail="القرار غير موجود.")
    return decision

@app.delete("/api/decisions/{decision_id}")
def remove_decision(decision_id: str):
    if not delete_decision(decision_id):
        raise HTTPException(status_code=404, detail="القرار غير موجود.")
    return {"deleted": True}

@app.post("/api/decisions/{decision_id}/analyze")
def run_analysis(decision_id: str):
    decision = get_decision(decision_id)
    if not decision:
        raise HTTPException(status_code=404, detail="القرار غير موجود.")
    status = check_ollama()
    if not status["ok"]:
        raise HTTPException(status_code=503, detail="Ollama غير متصل. شغّل Ollama ثم حاول مرة أخرى.")
    if not status["model_available"]:
        raise HTTPException(
            status_code=503,
            detail=f"الموديل {status['model']} غير مثبت. نفّذ: ollama pull {status['model']}"
        )
    try:
        result = analyze_decision(decision)
        save_analysis(decision_id, result)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"فشل التحليل: {str(exc)}") from exc

@app.post("/api/knowledge/upload")
async def upload_knowledge(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".txt", ".md"}:
        raise HTTPException(status_code=400, detail="ارفع ملف PDF أو TXT أو MD فقط.")
    safe_name = f"{uuid4().hex}{suffix}"
    destination = KNOWLEDGE_DIR / safe_name
    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        chunks = ingest_file(destination)
        return {"filename": file.filename, "chunks_indexed": chunks}
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"تعذر معالجة الملف: {str(exc)}") from exc
    finally:
        await file.close()

app.mount("/static", StaticFiles(directory=ROOT_DIR / "app" / "static"), name="static")
