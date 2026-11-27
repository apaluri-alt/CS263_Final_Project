# Made with ChatGPT.
"""Run every SQLite benchmark with: python3 run_benchmarks.py."""

import asyncio
import csv
import importlib
import multiprocessing
from pathlib import Path
import sys

from database import initialize_database


FRAMEWORKS = Path(__file__).resolve().parent / "frameworks"
CONCURRENCY_LEVELS = [1, 2, 4]
ROW_COUNTS = [1000, 5000, 10000]
RESULTS = Path(__file__).resolve().parent / "results" / "db_query_benchmarks.csv"


def run_benchmark(filename, row_count, concurrency, measure_memory, connection):
    """Run one framework function inside a spawned process."""
    sys.path.insert(0, str(FRAMEWORKS))
    module = importlib.import_module(filename.removesuffix(".py"))
    query = module.db_querying

    if filename == "async_framework.py":
        rows, seconds, memory_bytes, seconds_until_sort = asyncio.run(
            query(num_rows=row_count, measure_memory=measure_memory)
        )
    elif filename == "baseline_framework.py":
        rows, seconds, memory_bytes, seconds_until_sort = query(
            num_rows=row_count, measure_memory=measure_memory
        )
    else:
        rows, seconds, memory_bytes, seconds_until_sort = query(
            num_rows=row_count,
            concurrency=concurrency,
            measure_memory=measure_memory,
        )

    if sorted(row[0] for row in rows) != list(range(1, row_count + 1)):
        raise RuntimeError(f"Incorrect query results from {filename}")
    connection.send(memory_bytes if measure_memory else (seconds, seconds_until_sort))
    connection.close()


def measure(filename, row_count, concurrency, measure_memory):
    """Run one measurement in a fresh process and return its result."""
    context = multiprocessing.get_context("spawn")
    receiver, sender = context.Pipe(duplex=False)
    process = context.Process(
        target=run_benchmark,
        args=(filename, row_count, concurrency, measure_memory, sender),
    )
    process.start()
    sender.close()
    process.join()

    if process.exitcode != 0:
        receiver.close()
        process.close()
        raise SystemExit(f"Benchmark failed: {filename}, {row_count}, {concurrency}")

    result = receiver.recv()
    receiver.close()
    process.close()
    return result


def main():
    initialize_database()
    RESULTS.parent.mkdir(exist_ok=True)
    fieldnames = [
        "framework", "concurrency", "row_count", "seconds",
        "seconds_until_sort", "peak_memory_mib",
    ]
    results = []

    for filename in [
        "baseline_framework.py",
        "async_framework.py",
        "thread_framework.py",
        "multiprocessing_framework.py",
    ]:
        levels = [None] if filename in ["baseline_framework.py", "async_framework.py"] else CONCURRENCY_LEVELS
        for concurrency in levels:
            for row_count in ROW_COUNTS:
                seconds, seconds_until_sort = measure(
                    filename, row_count, concurrency, measure_memory=False
                )
                memory = measure(
                    filename, row_count, concurrency, measure_memory=True
                ) / 1024 ** 2
                results.append({
                    "framework": filename,
                    "concurrency": concurrency or "",
                    "row_count": row_count,
                    "seconds": seconds,
                    "seconds_until_sort": seconds_until_sort,
                    "peak_memory_mib": memory,
                })
                with RESULTS.open("w", newline="") as output:
                    writer = csv.DictWriter(output, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(results)


if __name__ == "__main__":
    main()
