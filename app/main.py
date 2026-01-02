from fastapi import FastAPI, Query
from app.coordinator import Coordinator
from app.db.init_db import init_db
from app.utils.audit import new_request_id

app = FastAPI(title="Returns & Warranty Intelligence Platform")


@app.on_event("startup")
def on_startup():
    init_db()



@app.get("/health")
def health():
    return {"status": "ok"}

coordinator = Coordinator()

@app.post("/chat")
async def chat(prompt: str):
    request_id = new_request_id()
    print(f"/chat Request ID: {request_id}")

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

# @app.post("/chat")
# def chat(prompt: str = Query(...)):
#     return {"reply": f"echo: {prompt}"}