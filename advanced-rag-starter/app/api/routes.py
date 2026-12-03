from pathlib import Path
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from app.ingestion.loader import extract_text
from app.rag.service import RAGService

router = APIRouter()
rag_service = RAGService()
MAX_UPLOAD_BYTES = 10 * 1024 * 1024

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    top_k: int = Field(default=4, ge=1, le=10)

@router.get("/health")
def health():
    return {"status": "ok", "service": "rag-api"}

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "document").name
    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 10 MB limit")
    try:
        text = extract_text(filename, content)
        chunks_added = rag_service.ingest(text, filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Document ingestion failed") from exc
    return {"filename": filename, "chunks_added": chunks_added, "message": "Document indexed successfully"}

@router.post("/chat")
def chat(request: ChatRequest):
    try:
        return rag_service.answer(request.question, request.top_k)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Generation or retrieval failed") from exc

@router.get("/documents")
def list_documents():
    try:
        return {"documents": rag_service.vector_store.list_sources()}
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Could not list documents") from exc
