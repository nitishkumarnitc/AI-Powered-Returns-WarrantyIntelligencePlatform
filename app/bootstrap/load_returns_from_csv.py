import csv
from datetime import datetime
from pathlib import Path

from app.db.repository import ReturnRepository
from app.rag.indexer import RAGIndexer
from app.utils.hashing import generate_idempotency_key

CSV_PATH = Path("data/raw/returns_sample.csv")

def load_returns_from_csv():
    repo = ReturnRepository()
    indexer = RAGIndexer()
    records = []

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found at {CSV_PATH.resolve()}")

    with CSV_PATH.open(newline="") as f:
        reader = csv.DictReader(f)
        print("CSV headers:", reader.fieldnames)

        for row in reader:
            print(f"IDEMPOTENCY {generate_idempotency_key(row)}")

            payload = {
                "idempotency_key": generate_idempotency_key(row),
                "order_id": row["order_id"],
                "product": row["product"],
                "product_name": row["product"],
                "category": row["category"],
                "return_reason": row["return_reason"],
                "normalized_reason": (
                    row["return_reason"]
                    .strip()
                    .lower()
                    .replace(" ", "_")
                ),
                "cost": int(row["cost"]),
                "approved_flag": row["approved_flag"].strip().lower() == "yes",
                "store_name": row["store_name"],
                "date": datetime.fromisoformat(row["date"]),
            }

            print(f"Payload: {payload}")

            record = repo.insert_idempotent(payload)

            # always append — existing records are valid
            if record:
                print("record inserted and appending record:", record)
                records.append(record)
            else:
                print("record not inserted and record not appended :  ",record)

    if records:
        print(f"Loaded {len(records)} returns and built FAISS index")
        indexer.index_returns(records)
    else:
        print(f"Indexing records not found, skipping")

    print(f"✅ Loaded {len(records)} returns and built FAISS index")

if __name__ == "__main__":
    load_returns_from_csv()
