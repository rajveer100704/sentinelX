import httpx
import os

class OllamaClient:
    """
    Real-world Ollama implementation for local, privacy-preserving AI calls.
    Interfaces with the local Ollama API (default: 11434).
    """
    def __init__(self):
        self.url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
        self.model = os.getenv("OLLAMA_MODEL", "mistral")

    async def generate(self, prompt: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(
                    self.url,
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                res.raise_for_status()
                return res.json().get("response", "")
        except Exception as e:
            # Propagate error so router can handle trace and fallback failure
            raise RuntimeError("ollama_failure") from e
