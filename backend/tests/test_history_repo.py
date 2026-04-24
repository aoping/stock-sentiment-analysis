import pytest
from app.db.database import init_db
from app.db.history_repo import HistoryRepo


@pytest.fixture
def tmp_db(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    return db_path


def test_insert_and_fetch(tmp_db):
    repo = HistoryRepo(tmp_db)
    repo.insert("fear_greed", "2026-04-24", 72.0)
    rows = repo.fetch("fear_greed", days=7)
    assert len(rows) == 1
    assert rows[0]["date"] == "2026-04-24"
    assert rows[0]["value"] == 72.0


def test_fetch_returns_sorted_by_date(tmp_db):
    repo = HistoryRepo(tmp_db)
    repo.insert("fear_greed", "2026-04-22", 60.0)
    repo.insert("fear_greed", "2026-04-24", 72.0)
    repo.insert("fear_greed", "2026-04-23", 65.0)
    rows = repo.fetch("fear_greed", days=7)
    dates = [r["date"] for r in rows]
    assert dates == sorted(dates)


def test_upsert_same_date(tmp_db):
    repo = HistoryRepo(tmp_db)
    repo.insert("fear_greed", "2026-04-24", 60.0)
    repo.insert("fear_greed", "2026-04-24", 72.0)
    rows = repo.fetch("fear_greed", days=7)
    assert len(rows) == 1
    assert rows[0]["value"] == 72.0
