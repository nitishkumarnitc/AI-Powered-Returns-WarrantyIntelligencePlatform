from fastapi import FastAPI
from app.coordinator import Coordinator

app = FastAPI(title="Returns & Warranty Intelligence Platform")

coordinator = Coordinator()


@app.post("/chat")
async def chat(prompt: str):
    result = coordinator.graph.invoke({
        "prompt": prompt,
        "intent": None,
        "response": None,
    })

    return {
        "response": result.get("response"),
        "intent": result.get("intent"),
    }
