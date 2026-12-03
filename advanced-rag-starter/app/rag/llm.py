import requests
from app.core.config import settings

SYSTEM_PROMPT = (
    "You are a careful document question-answering assistant. Answer using only "
    "the supplied context. If the context does not contain the answer, say: "
    "\"I cannot find that information in the uploaded documents.\" Do not invent facts."
)

class LLMClient:
    def generate(self, question: str, context: str) -> str:
        prompt = f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context}\n\nQUESTION:\n{question}\n\nANSWER:"
        if settings.llm_provider == "ollama":
            response = requests.post(
                f"{settings.ollama_base_url.rstrip('/')}/api/generate",
                json={"model": settings.ollama_model, "prompt": prompt, "stream": False},
                timeout=180,
            )
            response.raise_for_status()
            return response.json().get("response", "").strip()
        if settings.llm_provider == "openai_compatible":
            if not settings.openai_base_url or not settings.openai_api_key:
                raise RuntimeError("OPENAI_BASE_URL and OPENAI_API_KEY are required")
            response = requests.post(
                f"{settings.openai_base_url}/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={
                    "model": settings.openai_model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION:\n{question}"},
                    ],
                    "temperature": 0.1,
                },
                timeout=120,
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        raise RuntimeError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")
