import os
from pathlib import Path


def pytest_sessionstart(session) -> None:
    test_db_dir = Path(".pytest_cache")
    test_db_dir.mkdir(exist_ok=True)
    os.environ["EXTRACTIONS_DB_PATH"] = str(test_db_dir / "test_extractions.db")
