# Made with ChatGPT.
"""Sequential SQLite reads and sorting baseline."""

import random
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database import DATABASE, query_range

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from memory_usage import MemorySampler


def db_querying(num_rows=100, measure_memory=False):
    """Return (rows, seconds, peak_memory_bytes, seconds_until_sort)."""
    def query_records():
        with closing(sqlite3.connect(DATABASE, timeout=30)) as connection:
            return query_range(1, num_rows + 1, connection)

    if measure_memory:
        memory = MemorySampler(interval=0.001)
        memory.start()
    else:
        start = time.perf_counter()

    result = query_records()
    seconds_until_sort = None if measure_memory else time.perf_counter() - start
    rng = random.Random(42)
    sorted_numbers = sorted(rng.random() for _ in range(10_000))

    if measure_memory:
        return result, None, memory.stop(), seconds_until_sort
    return result, time.perf_counter() - start, None, seconds_until_sort
