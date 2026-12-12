"""Open only the requested local SQLite file. Creation is a bootstrap operation."""
import sqlite3
from pathlib import Path


def create_store(path, initialize):
    """Standalone fixtures may infer first use. A composed restart is explicit."""
    exists = Path(path).exists()
    if initialize is None:
        return not exists
    if type(initialize) is not bool or initialize == exists:
        raise ValueError("inconsistent Agent storage lifecycle")
    return initialize


def connect_store(path, *, create=False):
    mode = "rwc" if create is True else "rw"
    uri = Path(path).absolute().as_uri() + "?mode=" + mode
    return sqlite3.connect(uri, uri=True, isolation_level=None)


def require_tables(db, *names):
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
    if not tables.issuperset(names):
        raise ValueError("incomplete Agent database")
