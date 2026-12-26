from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi import Request
from ratelimit import allow

from providers import FakeProvider, OllamaProvider

app = FastAPI()


class FailingProvider(FakeProvider):
    async def complete(self, prompt: str) -> str:
        raise RuntimeError(f"{self.name} is down")


providers = [
    FailingProvider("openai"),
     OllamaProvider(),
    FakeProvider("anthropic"),
]


class ChatRequest(BaseModel):
    prompt: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
async def chat(req: ChatRequest, request: Request):
    client_id = request.client.host
    if not await allow(client_id):
        raise HTTPException(status_code=429, detail="Too many requests")
    errors = []
    for provider in providers:
        try:
            answer = await provider.complete(req.prompt)
            return {"provider": provider.name, "answer": answer, "failed": errors}
        except Exception as e:
            errors.append(str(e))
    raise HTTPException(status_code=502, detail=errors)