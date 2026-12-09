"""SQLite foundation; migrations are trusted, static application SQL."""
import sqlite3


def connect(path):
    if sqlite3.sqlite_version_info < (3, 37, 0):
        raise RuntimeError('SQLite STRICT support required')
    conn = sqlite3.connect(path, isolation_level=None)
    try:
        conn.execute('PRAGMA foreign_keys=ON')
        if conn.execute('PRAGMA journal_mode=WAL').fetchone()[0] != 'wal':
            raise RuntimeError('WAL required')
        return conn
    except BaseException:
        conn.close()
        raise


def migrate(conn, migrations):
    """Apply contiguous migrations atomically; no executescript implicit commit."""
    if conn.in_transaction:
        raise ValueError('migration requires idle connection')
    if tuple(v for v, _ in migrations) != tuple(range(1, len(migrations) + 1)):
        raise ValueError('noncontiguous migrations')
    conn.execute('BEGIN IMMEDIATE')
    try:
        current = conn.execute('PRAGMA user_version').fetchone()[0]
        if not 0 <= current <= len(migrations):
            raise ValueError('unsupported schema version')
        for version, statements in migrations[current:]:
            for statement in statements:
                conn.execute(statement)
            conn.execute(f'PRAGMA user_version={version}')
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
