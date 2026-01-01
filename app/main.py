from fastapi import FastAPI
from app.coordinator import Coordinator
from app.utils.audit import new_request_id

app = FastAPI(title="Returns & Warranty Intelligence Platform")

coordinator = Coordinator()


@app.post("/chat")
async def chat(prompt: str):
    request_id = new_request_id()

    result = coordinator.graph.invoke({
        "prompt": prompt,
        "intent": None,
        "response": None,
        "request_id": request_id,
    })

    return {
        "request_id": request_id,
        "response": result.get("response"),
        "trace": coordinator.tracer.export(),
    }
