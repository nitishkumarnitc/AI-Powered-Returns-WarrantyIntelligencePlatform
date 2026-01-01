import uuid

from sqlalchemy.exc import IntegrityError

from app.db.connection import SessionLocal
from app.db.models import Return, OutboxEvent


class ReturnRepository:
    def insert_idempotent(self, data: dict) -> Return:
        db = SessionLocal()

        try:
            record = Return(**data)
            db.add(record)

            outbox = OutboxEvent(
                id=str(uuid.uuid4()),
                aggregate_id=record.id,
                event_type="RETURN_CREATED",
            )
            db.add(outbox)

            db.commit()
            db.refresh(record)
            return record

        except IntegrityError:
            db.rollback()
            existing = (
                db.query(Return)
                .filter(Return.idempotency_key == data["idempotency_key"])
                .first()
            )
            return existing

        finally:
            db.close()

    def list_all(self):
        db=SessionLocal()
        rows=db.query(Return).all()
        db.close()
        return rows


