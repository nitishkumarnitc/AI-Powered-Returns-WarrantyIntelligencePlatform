import time
from app.workers.indexer_worker import IndexerWorker

worker = IndexerWorker()

while True:
    worker.run_once()
    time.sleep(5)
