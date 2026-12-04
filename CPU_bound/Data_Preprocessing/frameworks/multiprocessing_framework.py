# Made with ChatGPT.
"""Multiprocessing numeric preprocessing for the three datasets."""

import csv
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import time
import sys

# Share the project-wide sampler across workloads.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from memory_usage import MemorySampler

DATASETS = Path(__file__).resolve().parent.parent / "Datasets"

def preprocess_boston(dataset=DATASETS / "Boston-house-price-data.csv", concurrency=1, *, measure_memory=False):
    """Standardize numeric columns in the Boston housing dataset."""
    if measure_memory:
        memory = MemorySampler(interval=0.001)
        memory.start()
    else:
        start = time.perf_counter()

    with open(dataset, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        rows = list(reader)

    numeric_columns = list(rows[0])

    means = {}
    scales = {}
    for column in numeric_columns:
        values = [float(row[column]) for row in rows]
        means[column] = sum(values) / len(values)
        variance = sum((value - means[column]) ** 2 for value in values) / len(values)
        scales[column] = math.sqrt(variance) or 1.0

    if not measure_memory:
        standardization_start = time.perf_counter()
    cells = [[(float(row[column]) - means[column], scales[column]) for column in numeric_columns] for row in rows]
    workers = min(concurrency, len(cells))
    chunk_size = math.ceil(len(cells) / workers) if cells else 1
    chunks = [cells[index:index + chunk_size] for index in range(0, len(cells), chunk_size)]
    with ProcessPoolExecutor(max_workers=workers) as executor:
        parts = list(executor.map(standardize_section, chunks))
    processed = []
    for part in parts:
        processed.extend(part)

    if not measure_memory:
        standardization_seconds = time.perf_counter() - standardization_start
    else:
        standardization_seconds = None

    if measure_memory:
        peak_memory_bytes = memory.stop()
        elapsed_seconds = None
    else:
        elapsed_seconds = time.perf_counter() - start
        peak_memory_bytes = None

    return processed, elapsed_seconds, peak_memory_bytes, standardization_seconds

def preprocess_quake(dataset=DATASETS / "dataset_2195_quake.csv", concurrency=1, *, measure_memory=False):
    """Standardize numeric columns in the earthquake dataset."""
    if measure_memory:
        memory = MemorySampler(interval=0.001)
        memory.start()
    else:
        start = time.perf_counter()

    with open(dataset, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        rows = list(reader)

    numeric_columns = list(rows[0])

    means = {}
    scales = {}
    for column in numeric_columns:
        values = [float(row[column]) for row in rows]
        means[column] = sum(values) / len(values)
        variance = sum((value - means[column]) ** 2 for value in values) / len(values)
        scales[column] = math.sqrt(variance) or 1.0

    if not measure_memory:
        standardization_start = time.perf_counter()
    cells = [[(float(row[column]) - means[column], scales[column]) for column in numeric_columns] for row in rows]
    workers = min(concurrency, len(cells))
    chunk_size = math.ceil(len(cells) / workers) if cells else 1
    chunks = [cells[index:index + chunk_size] for index in range(0, len(cells), chunk_size)]
    with ProcessPoolExecutor(max_workers=workers) as executor:
        parts = list(executor.map(standardize_section, chunks))
    processed = []
    for part in parts:
        processed.extend(part)

    if not measure_memory:
        standardization_seconds = time.perf_counter() - standardization_start
    else:
        standardization_seconds = None

    if measure_memory:
        peak_memory_bytes = memory.stop()
        elapsed_seconds = None
    else:
        elapsed_seconds = time.perf_counter() - start
        peak_memory_bytes = None

    return processed, elapsed_seconds, peak_memory_bytes, standardization_seconds

def preprocess_diamonds(dataset=DATASETS / "diamonds.csv", concurrency=1, *, measure_memory=False):
    """Standardize numeric columns in the diamonds dataset."""
    if measure_memory:
        memory = MemorySampler(interval=0.001)
        memory.start()
    else:
        start = time.perf_counter()

    with open(dataset, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        rows = list(reader)

    numeric_columns = ["carat", "depth", "table", "x", "y", "z", "price"]

    means = {}
    scales = {}
    for column in numeric_columns:
        values = [float(row[column]) for row in rows]
        means[column] = sum(values) / len(values)
        variance = sum((value - means[column]) ** 2 for value in values) / len(values)
        scales[column] = math.sqrt(variance) or 1.0

    if not measure_memory:
        standardization_start = time.perf_counter()
    cells = [[(float(row[column]) - means[column], scales[column]) for column in numeric_columns] for row in rows]
    workers = min(concurrency, len(cells))
    chunk_size = math.ceil(len(cells) / workers) if cells else 1
    chunks = [cells[index:index + chunk_size] for index in range(0, len(cells), chunk_size)]
    with ProcessPoolExecutor(max_workers=workers) as executor:
        parts = list(executor.map(standardize_section, chunks))
    processed = []
    for part in parts:
        processed.extend(part)

    if not measure_memory:
        standardization_seconds = time.perf_counter() - standardization_start
    else:
        standardization_seconds = None

    if measure_memory:
        peak_memory_bytes = memory.stop()
        elapsed_seconds = None
    else:
        elapsed_seconds = time.perf_counter() - start
        peak_memory_bytes = None

    return processed, elapsed_seconds, peak_memory_bytes, standardization_seconds

def preprocess_taxi(dataset=DATASETS / "train.csv", concurrency=1, *, measure_memory=False):
    """Standardize numeric columns in the taxi trip dataset."""
    if measure_memory:
        memory = MemorySampler(interval=0.001)
        memory.start()
    else:
        start = time.perf_counter()

    with open(dataset, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        rows = list(reader)

    numeric_columns = ["vendor_id", "passenger_count", "pickup_longitude", "pickup_latitude", "dropoff_longitude", "dropoff_latitude", "trip_duration"]

    means = {}
    scales = {}
    for column in numeric_columns:
        values = [float(row[column]) for row in rows]
        means[column] = sum(values) / len(values)
        variance = sum((value - means[column]) ** 2 for value in values) / len(values)
        scales[column] = math.sqrt(variance) or 1.0

    if not measure_memory:
        standardization_start = time.perf_counter()
    cells = [[(float(row[column]) - means[column], scales[column]) for column in numeric_columns] for row in rows]
    workers = min(concurrency, len(cells))
    chunk_size = math.ceil(len(cells) / workers) if cells else 1
    chunks = [cells[index:index + chunk_size] for index in range(0, len(cells), chunk_size)]
    with ProcessPoolExecutor(max_workers=workers) as executor:
        parts = list(executor.map(standardize_section, chunks))
    processed = []
    for part in parts:
        processed.extend(part)

    if not measure_memory:
        standardization_seconds = time.perf_counter() - standardization_start
    else:
        standardization_seconds = None

    if measure_memory:
        peak_memory_bytes = memory.stop()
        elapsed_seconds = None
    else:
        elapsed_seconds = time.perf_counter() - start
        peak_memory_bytes = None

    return processed, elapsed_seconds, peak_memory_bytes, standardization_seconds


def standardize_section(cells):
    return [
        [difference / scale for difference, scale in row]
        for row in cells
    ]
