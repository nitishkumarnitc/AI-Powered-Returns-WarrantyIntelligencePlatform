from app.db.connection import SessionLocal
from app.db.models import AuditEvent
import uuid

def log_audit_event(
    *,
    request_id: str,
    actor: str,
    component: str,
    action: str,
    details: dict | None = None,
):
    db = SessionLocal()

    event = AuditEvent(
        request_id=request_id,
        actor=actor,
        component=component,
        action=action,
        details=details or {}
    )

    db.add(event)
    db.commit()
    db.close()

def new_request_id()-> str:
    return str(uuid.uuid4())

