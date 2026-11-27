# Made with ChatGPT.
"""Divide SQLite reads among threads, then sort."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import random
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database import DATABASE, query_range

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from memory_usage import MemorySampler


def db_querying(num_rows=100, concurrency=1, measure_memory=False):
    """Return (rows, seconds, peak_memory_bytes, seconds_until_sort)."""
    def query_records(start_id, end_id):
        with closing(sqlite3.connect(DATABASE, timeout=30)) as connection:
            return query_range(start_id, end_id, connection)

    if measure_memory:
        memory = MemorySampler(interval=0.001)
        memory.start()
    else:
        start = time.perf_counter()

    chunk_size = (num_rows + concurrency - 1) // concurrency
    sections = [
        (start_id, min(start_id + chunk_size, num_rows + 1))
        for start_id in range(1, num_rows + 1, chunk_size)
    ]
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(query_records, *section) for section in sections]
        parts = [future.result() for future in futures]
    result = [row for part in parts for row in part]
    seconds_until_sort = None if measure_memory else time.perf_counter() - start
    rng = random.Random(42)
    sorted_numbers = sorted(rng.random() for _ in range(10_000))

    if measure_memory:
        return result, None, memory.stop(), seconds_until_sort
    return result, time.perf_counter() - start, None, seconds_until_sort
