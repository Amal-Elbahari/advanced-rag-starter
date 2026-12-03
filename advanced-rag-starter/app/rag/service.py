from app.core.config import settings
from app.ingestion.chunker import split_text
from app.rag.vector_store import VectorStore
from app.rag.llm import LLMClient

class RAGService:
    def __init__(self, vector_store=None, llm_client=None):
        self.vector_store = vector_store or VectorStore()
        self.llm_client = llm_client or LLMClient()

    def ingest(self, text: str, source: str) -> int:
        chunks = split_text(text, settings.chunk_size, settings.chunk_overlap)
        return self.vector_store.add_chunks(chunks, source)

    def answer(self, question: str, top_k: int | None = None) -> dict:
        question = question.strip()
        if not question:
            raise ValueError("Question cannot be empty")
        retrieved = self.vector_store.search(question, top_k or settings.top_k)
        if not retrieved:
            return {"answer": "No documents have been indexed yet. Upload a document first.", "sources": []}
        context = "\n\n".join(
            f"[Source: {item['source']} | Chunk: {item['chunk_index']}]\n{item['content']}"
            for item in retrieved
        )
        answer = self.llm_client.generate(question, context)
        sources = [
            {"source": item["source"], "chunk_index": item["chunk_index"],
             "distance": item["distance"], "excerpt": item["content"][:300]}
            for item in retrieved
        ]
        return {"answer": answer, "sources": sources}
