import httpx
from abc import ABC, abstractmethod


class Provider(ABC):
    name: str

    @abstractmethod
    async def complete(self, prompt: str) -> str:
        """Take a prompt, give back an answer."""


class FakeProvider(Provider):
    def __init__(self, name: str):
        self.name = name

    async def complete(self, prompt: str) -> str:
        return f"[{self.name}] you said: {prompt}"

class OllamaProvider(Provider):
    def __init__(self, model: str = "llama3.2", url: str = "http://localhost:11434"):
        self.name = "ollama"
        self.model = model
        self.url = url

    async def complete(self, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                f"{self.url}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
            )
            r.raise_for_status()
            return r.json()["response"]