from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Document RAG Assistant",
    description="Upload documents and ask questions grounded in their content.",
    version="1.0.0",
)
app.include_router(router)

@app.get("/")
def root():
    return {"message": "Welcome to the Document RAG Assistant", "docs": "/docs", "health": "/health"}
