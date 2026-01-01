from app.db.connection import SessionLocal
from app.db.models import OutboxEvent, Return
from app.rag.indexer import RAGIndexer
from app.utils.retry import retry
from app.utils.circuit_breaker import CircuitBreaker

class IndexerWorker:
    def __init__(self):
        self.indexer = RAGIndexer()
        self.breaker = CircuitBreaker()

    def run_once(self):
        if not self.breaker.allow():
            return  # fail fast

        db = SessionLocal()

        events = (
            db.query(OutboxEvent)
            .filter(OutboxEvent.processed == False)
            .limit(10)
            .all()
        )

        for event in events:
            try:
                record = db.query(Return).get(event.aggregate_id)
                if not record:
                    continue

                retry(
                    fn=lambda: self.indexer.index_returns([record]),
                    exceptions=(Exception,),
                )

                event.processed = True
                db.add(event)
                self.breaker.record_success()

            except Exception:
                self.breaker.record_failure()
                break  # stop batch on systemic failure

        db.commit()
        db.close()
