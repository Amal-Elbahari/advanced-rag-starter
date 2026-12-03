# Local & Cloud RAG Assistant

An intermediate-level Retrieval-Augmented Generation project using **FastAPI, Sentence Transformers, ChromaDB, Ollama and Docker**.

Features:
- Upload PDF, TXT and Markdown documents.
- Extract text, split it into overlapping chunks and create semantic embeddings.
- Store embeddings in persistent ChromaDB.
- Retrieve relevant passages for a question.
- Generate answers grounded in retrieved context.
- Return source names, chunk indexes and excerpts.
- Automated tests that run without an LLM or model download.

> This project runs free locally with Ollama. Public cloud deployment requires an accessible inference provider and suitable hosting. Free tiers have quotas, sleep behaviour and storage limitations.

## Architecture

```mermaid
flowchart TD
 A[PDF / TXT / MD] --> B[FastAPI upload]
 B --> C[Text extraction] --> D[Chunking]
 D --> E[Sentence Transformers embeddings]
 E --> F[(ChromaDB)]
 Q[Question] --> R[Query embedding] --> F
 F --> S[Relevant chunks] --> T[Grounded prompt]
 T --> U[Ollama or OpenAI-compatible LLM]
 U --> V[Answer + source references]
```

## Structure

```text
app/
  api/routes.py
  core/config.py
  ingestion/loader.py
  ingestion/chunker.py
  rag/embeddings.py
  rag/vector_store.py
  rag/llm.py
  rag/service.py
  main.py
tests/
  test_chunker.py
  test_loader.py
  test_api.py
.github/workflows/ci.yml
Dockerfile
docker-compose.yml
requirements.txt
.env.example
```

## Run locally (Windows)

Requirements: Python 3.11+, Git, and Ollama. 8 GB RAM is recommended.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Install Ollama from https://ollama.com/download, then:

```powershell
ollama pull llama3.2:3b
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000/docs. The embedding model downloads the first time it is used.

## Run locally (macOS / Linux)

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
ollama pull llama3.2:3b
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API examples

Upload a document:

```bash
curl -X POST http://localhost:8000/documents/upload -F "file=@sample.txt"
```

Ask a question:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"Explain how RAG works","top_k":4}'
```

List indexed document names:

```bash
curl http://localhost:8000/documents
```

API documentation: http://localhost:8000/docs

## Docker Compose

Docker Desktop is required.

```bash
cp .env.example .env
docker compose up --build -d
docker compose exec ollama ollama pull llama3.2:3b
```

Then open http://localhost:8000/docs.

Logs: `docker compose logs -f api`  
Stop: `docker compose down`  
Delete persisted volumes: `docker compose down -v`

## Configuration

Copy `.env.example` to `.env`. Important settings:

| Variable | Default | Purpose |
|---|---|---|
| `CHROMA_DIR` | `./data/chroma` | Vector database location |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Embedding model |
| `CHUNK_SIZE` | `800` | Chunk size in characters |
| `CHUNK_OVERLAP` | `120` | Chunk overlap |
| `TOP_K` | `4` | Number of retrieved passages |
| `LLM_PROVIDER` | `ollama` | `ollama` or `openai_compatible` |
| `OLLAMA_MODEL` | `llama3.2:3b` | Local model name |

For a hosted OpenAI-compatible inference API, configure `LLM_PROVIDER=openai_compatible`, `OPENAI_BASE_URL`, `OPENAI_API_KEY`, and `OPENAI_MODEL`. Keep secrets in environment variables; never commit `.env`.

## Tests

```bash
pytest -q
```

The tests mock application services and do not require Ollama or a downloaded embedding model.

## Free deployment strategy

**Best first deployment: local Docker.** It is genuinely free and avoids public-hosting constraints.

For a public demo, consider a Hugging Face Docker Space:
1. Create a Docker Space at https://huggingface.co/spaces.
2. Push/import this repository.
3. Configure the Space secrets and variables for an OpenAI-compatible inference endpoint:
   - `LLM_PROVIDER=openai_compatible`
   - `OPENAI_BASE_URL`
   - `OPENAI_API_KEY` (secret)
   - `OPENAI_MODEL`
4. Set the container port to the Space's expected port (`7860`) if required by its configuration.

A free Space can sleep and local files may not persist. ChromaDB's indexed data may be lost after a rebuild unless persistent storage is configured. Hosted inference providers have independent quotas and terms; free API access is not guaranteed. This starter is not a one-click production deployment.

## Publish to GitHub

Create a public repository named `advanced-rag-starter`, then run:

```bash
git init
git add .
git commit -m "feat: build semantic RAG API with FastAPI and ChromaDB"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/advanced-rag-starter.git
git push -u origin main
```

Suggested description:
`A document question-answering RAG API using FastAPI, Sentence Transformers, ChromaDB and Ollama.`

Suggested topics: `rag`, `generative-ai`, `fastapi`, `chromadb`, `sentence-transformers`, `ollama`, `llm`, `python`.

## Known limitations

- Scanned PDFs need OCR; pypdf extracts embedded text only.
- Retrieval quality depends on chunking and the embedding model.
- The model can still hallucinate; verify important claims against source excerpts.
- The upload endpoint has a 10 MB limit but this demo is not hardened for untrusted public traffic.
- Do not upload confidential or personal documents without permission.

## Next portfolio upgrades

Hybrid search (BM25 + dense retrieval), cross-encoder reranking, streaming, document deletion, evaluation (faithfulness and retrieval recall), observability, authentication, and a Streamlit UI.
