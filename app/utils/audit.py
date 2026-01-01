from app.db.connection import SessionLocal
from app.db.models import AuditEvent
import uuid

def log_audit_event(*,request_id, actor, component:str, action:str, metadata:dict| None = None):
    db=SessionLocal()
    event = AuditEvent(
        request_id=request_id,
        actor=actor,
        component=component,
        action=action,
        metadata=metadata or {},
    )
    db.add(event)
    db.commit()
    db.close()

def new_request_id()-> str:
    return str(uuid.uuid4())

