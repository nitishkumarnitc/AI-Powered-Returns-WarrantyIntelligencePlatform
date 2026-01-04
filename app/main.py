from fastapi import FastAPI
from datetime import datetime

from app.coordinator import Coordinator
from app.session_store import SESSION_STORE
from app.utils.audit import new_request_id
from app.db.init_db import init_db

app = FastAPI(title="Returns Intelligence Platform")

coordinator = Coordinator()


@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(prompt: str, request_id: str | None = None):
    if not request_id:
        request_id = new_request_id()

    state = SESSION_STORE.get(request_id)
    state.update({
        "prompt": prompt,
        "request_id": request_id,
        "created_at": datetime.utcnow(),
    })

    result = coordinator.graph.invoke(state)
    SESSION_STORE.set(request_id, result)

    return {
        "request_id": request_id,
        "message": result["response"],
    }
