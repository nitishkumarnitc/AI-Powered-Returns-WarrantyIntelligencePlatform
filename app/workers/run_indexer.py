import time
from app.db.init_db import init_db
from app.workers.indexer_worker import IndexerWorker
init_db()

worker = IndexerWorker()
while True:
    worker.run_once()
    time.sleep(100)
