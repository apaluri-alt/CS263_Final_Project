# Made with ChatGPT.
"""Local SQLite data and lookup shared by all frameworks."""

from contextlib import closing
from pathlib import Path
import random
import sqlite3


DATABASE = Path(__file__).resolve().parent / "benchmark.sqlite3"
ROW_COUNT = 10_000
INSERT_SQL = "INSERT INTO records (id, val1, val2) VALUES (?, ?, ?)"
QUERY_SQL = (
    "SELECT id, val1, val2 FROM records "
    "WHERE id >= ? AND id < ? ORDER BY id"
)


def initialize_database():
    """Populate the read-only workload before measurements begin."""
    with closing(sqlite3.connect(DATABASE)) as connection:
        connection.execute("DROP TABLE IF EXISTS records")
        connection.execute(
            "CREATE TABLE records ("
            "id INTEGER PRIMARY KEY, val1 INTEGER NOT NULL, val2 INTEGER NOT NULL)"
        )
        connection.executemany(
            INSERT_SQL, (make_row(row_id) for row_id in range(1, ROW_COUNT + 1))
        )
        connection.commit()


def make_row(row_id):
    """Build one row with reproducible random integer values."""
    rng = random.Random(row_id)
    return (row_id, rng.randint(0, 1_000_000), rng.randint(0, 1_000_000))


def query_range(first_id, last_id, connection):
    """Read a worker's assigned rows with one SQL query."""
    return connection.execute(QUERY_SQL, (first_id, last_id)).fetchall()
