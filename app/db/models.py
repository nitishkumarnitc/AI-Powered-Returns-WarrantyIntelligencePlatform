from sqlalchemy import Column, String, Integer, Boolean, DateTime, UniqueConstraint, JSON
from sqlalchemy.orm import declarative_base
from datetime import datetime
import uuid
Base=declarative_base()
class Return(Base):
    __tablename__="returns"
    id=Column(String, primary_key=True, default=lambda : str(uuid.uuid4()))
    idempotency_key=Column(String, nullable=False)
    order_id=Column(String,nullable=False)
    product=Column(String,nullable=False)
    category=Column(String,nullable=False)
    return_reason=Column(String,nullable=False)
    normalised_reason=Column(String)
    cost=Column(Integer,nullable=False)
    approved_flag=Column(Boolean,nullable=False)
    store_name=Column(String,nullable=False)
    date=Column(DateTime,nullable=False, default=datetime.utcnow())
    product_name=Column(String,nullable=False)
    created_at = Column(DateTime,nullable=False, default=datetime.utcnow())
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_return_idempotency"),
    )

class OutboxEvent(Base):
    __tablename__ = "outbox_events"

    id = Column(String, primary_key=True)
    aggregate_id = Column(String, nullable=False)  # return_id
    event_type = Column(String, nullable=False)    # RETURN_CREATED
    processed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    request_id = Column(String, nullable=False)

    actor = Column(String, nullable=False)        # user / system
    component = Column(String, nullable=False)    # coordinator / agent
    action = Column(String, nullable=False)       # route / insert / query
    metadata = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)