# Made with ChatGPT.
"""Queue SQLite reads with aiosqlite, then sort while they execute."""

import asyncio
import random
import sys
import time
from pathlib import Path

import aiosqlite

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database import DATABASE, QUERY_SQL

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from memory_usage import MemorySampler


async def db_querying(num_rows=100, measure_memory=False):
    """Return (rows, seconds, peak_memory_bytes, seconds_until_sort)."""
    queries_queued = asyncio.Event()

    async def query_records(connection):
        queries_queued.set()
        return await connection.execute_fetchall(QUERY_SQL, (1, num_rows + 1))

    if measure_memory:
        memory = MemorySampler(interval=0.001)
        memory.start()
    else:
        start = time.perf_counter()

    async with aiosqlite.connect(DATABASE, timeout=30) as connection:
        query_task = asyncio.create_task(query_records(connection))
        await queries_queued.wait()
        seconds_until_sort = None if measure_memory else time.perf_counter() - start
        rng = random.Random(42)
        sorted_numbers = sorted(rng.random() for _ in range(10_000))
        result = await query_task

    if measure_memory:
        return result, None, memory.stop(), seconds_until_sort
    return result, time.perf_counter() - start, None, seconds_until_sort
