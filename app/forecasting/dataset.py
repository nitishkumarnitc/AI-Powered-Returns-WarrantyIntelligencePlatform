import pandas as pd
from sqlalchemy import func

from app.db.connection import SessionLocal
from app.db.models import Return


def load_daily_returns() -> pd.DataFrame:
    """
    Loads daily return volume from the transactional database.

    Output schema (Prophet-ready):
    - date (datetime)
    - count (int)
    """
    db = SessionLocal()

    try:
        rows = (
            db.query(
                func.date(Return.created_at).label("date"),
                func.count(Return.id).label("count"),
            )
            .group_by(func.date(Return.created_at))
            .order_by(func.date(Return.created_at))
            .all()
        )

        if not rows:
            # Safe fallback for cold start
            return pd.DataFrame(columns=["date", "count"])

        df = pd.DataFrame(rows, columns=["date", "count"])
        df["date"] = pd.to_datetime(df["date"])

        return df

    finally:
        db.close()