import chromadb
from app.core.config import settings
from app.rag.embeddings import embed_texts

class VectorStore:
    def __init__(self, client=None, collection=None):
        self.client = client or chromadb.PersistentClient(path=settings.chroma_dir)
        self.collection = collection or self.client.get_or_create_collection(
            name=settings.collection_name, metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(self, chunks: list[str], source: str) -> int:
        if not chunks:
            return 0
        ids = [f"{source}:{i}" for i in range(len(chunks))]
        metadatas = [{"source": source, "chunk_index": i} for i in range(len(chunks))]
        self.collection.upsert(
            ids=ids, documents=chunks, metadatas=metadatas,
            embeddings=embed_texts(chunks),
        )
        return len(chunks)

    def search(self, query: str, top_k: int = 4) -> list[dict]:
        count = self.collection.count()
        if count == 0:
            return []
        result = self.collection.query(
            query_embeddings=embed_texts([query]),
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"],
        )
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        return [
            {"content": doc, "source": meta.get("source", "unknown"),
             "chunk_index": meta.get("chunk_index", -1), "distance": distance}
            for doc, meta, distance in zip(docs, metas, distances)
        ]

    def list_sources(self) -> list[str]:
        records = self.collection.get(include=["metadatas"])
        return sorted({m.get("source", "unknown") for m in records.get("metadatas", [])})
