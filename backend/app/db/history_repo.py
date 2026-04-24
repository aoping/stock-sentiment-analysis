from app.db.database import get_connection, init_db


class HistoryRepo:
    def __init__(self, db_path: str):
        self._db_path = db_path
        init_db(db_path)

    def insert(self, indicator: str, date: str, value: float) -> None:
        with get_connection(self._db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO market_history (indicator, date, value) VALUES (?, ?, ?)",
                (indicator, date, value),
            )
            conn.commit()

    def fetch(self, indicator: str, days: int = 30) -> list[dict]:
        with get_connection(self._db_path) as conn:
            rows = conn.execute(
                """
                SELECT date, value FROM market_history
                WHERE indicator = ?
                ORDER BY date DESC
                LIMIT ?
                """,
                (indicator, days),
            ).fetchall()
        # reverse to return chronological order for charts
        return [{"date": r["date"], "value": r["value"]} for r in reversed(rows)]
