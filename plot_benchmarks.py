#Made with ChatGPT.
import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "CPU_bound/Matrix_Multiplication/results/matrix_multiplication_benchmarks.csv"
OUTPUT = ROOT / "graphs/matrix_multiplication.png"
NETWORK_SOURCE = ROOT / "IO_bound/Networking/results/networking_benchmarks.csv"
NETWORK_OUTPUT = ROOT / "graphs/networking_requests.png"
PREPROCESS_SOURCE = ROOT / "CPU_bound/Data_Preprocessing/results/preprocessing_benchmarks.csv"
PREPROCESS_OUTPUT = ROOT / "graphs/data_preprocessing.png"
DB_SOURCE = ROOT / "IO_bound/DB/results/db_query_benchmarks.csv"
DB_OUTPUT = ROOT / "graphs/database_queries.png"
SIZES = (128, 512, 2048)
REQUEST_COUNTS = (100, 500, 1000)
LABELS = ("Baseline", "Async", "Thread 1", "Thread 2", "Thread 4",
          "Process 1", "Process 2", "Process 4")
COLORS = ("#64748b", "#0891b2", "#2563eb", "#2563eb", "#2563eb",
          "#d97706", "#d97706", "#d97706")


def label(row):
    framework = row["framework"]
    if framework.startswith("baseline"):
        return "Baseline"
    if framework.startswith("async"):
        return "Async"
    return ("Thread" if framework.startswith("thread") else "Process") + f" {row['concurrency']}"


def plot_matrix():
    with SOURCE.open(newline="") as source:
        rows = list(csv.DictReader(source))

    fig, axes = plt.subplots(3, 2, figsize=(16, 10.5), layout="constrained")
    positions = np.arange(len(LABELS))

    for row_index, size in enumerate(SIZES):
        by_label = {label(row): row for row in rows if int(row["matrix_size"]) == size}
        missing = set(LABELS) - set(by_label)
        if missing:
            raise ValueError(f"Missing results for {size}: {sorted(missing)}")

        times_ms = [float(by_label[name]["seconds"]) * 1000 for name in LABELS]
        memory_mib = [float(by_label[name]["peak_memory_mib"]) for name in LABELS]

        for column_index, (values, unit) in enumerate(((times_ms, "Execution time (ms)"),
                                                        (memory_mib, "Peak RSS (MiB)"))):
            axis = axes[row_index, column_index]
            bars = axis.barh(positions, values, color=COLORS, height=0.7)
            axis.invert_yaxis()
            axis.set_yticks(positions, LABELS if column_index == 0 else [""] * len(LABELS))
            axis.set_xlim(0, max(values) * 1.23)
            axis.set_xlabel(unit)
            axis.set_title(f"{size} × {size}  ·  {unit}", loc="left", fontweight="bold")
            axis.grid(axis="x", color="#e2e8f0", linewidth=0.7)
            axis.set_axisbelow(True)
            axis.tick_params(axis="y", length=0)
            axis.spines[["top", "right", "left"]].set_visible(False)
            for bar, value in zip(bars, values):
                axis.text(value + max(values) * 0.012,
                          bar.get_y() + bar.get_height() / 2,
                          f"{value:,.1f}" if column_index == 1 else f"{value:.3g}",
                          va="center", fontsize=8)

    fig.suptitle("Matrix multiplication", fontsize=18, fontweight="bold")
    OUTPUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUTPUT, dpi=180, facecolor="white")
    plt.close(fig)
    print(OUTPUT)


def plot_network():
    with NETWORK_SOURCE.open(newline="") as source:
        rows = list(csv.DictReader(source))

    fig, axes = plt.subplots(3, 2, figsize=(16, 10.5), layout="constrained")
    positions = np.arange(len(LABELS))

    for row_index, count in enumerate(REQUEST_COUNTS):
        by_label = {label(row): row for row in rows if int(row["packet_count"]) == count}
        missing = set(LABELS) - set(by_label)
        if missing:
            raise ValueError(f"Missing results for {count} requests: {sorted(missing)}")

        times = [float(by_label[name]["seconds"]) for name in LABELS]
        memory_mib = [float(by_label[name]["peak_memory_mib"]) for name in LABELS]

        for column_index, (values, unit) in enumerate(((times, "Execution time (s)"),
                                                        (memory_mib, "Peak RSS (MiB)"))):
            axis = axes[row_index, column_index]
            bars = axis.barh(positions, values, color=COLORS, height=0.7)
            axis.invert_yaxis()
            axis.set_yticks(positions, LABELS if column_index == 0 else [""] * len(LABELS))
            axis.set_xlim(0, max(values) * 1.23)
            axis.set_xlabel(unit)
            axis.set_title(f"{count:,} requests  ·  {unit}", loc="left", fontweight="bold")
            axis.grid(axis="x", color="#e2e8f0", linewidth=0.7)
            axis.set_axisbelow(True)
            axis.tick_params(axis="y", length=0)
            axis.spines[["top", "right", "left"]].set_visible(False)
            for bar, value in zip(bars, values):
                axis.text(value + max(values) * 0.012,
                          bar.get_y() + bar.get_height() / 2,
                          f"{value:.3g}", va="center", fontsize=8)

    fig.suptitle("Networking requests", fontsize=18, fontweight="bold")
    NETWORK_OUTPUT.parent.mkdir(exist_ok=True)
    fig.savefig(NETWORK_OUTPUT, dpi=180, facecolor="white")
    plt.close(fig)
    print(NETWORK_OUTPUT)


def plot_groups(title, source_path, output_path, groups, measurements):
    """Plot time and RSS for named input groups on linear, raw-value axes."""
    with source_path.open(newline="") as source:
        rows = list(csv.DictReader(source))

    fig, axes = plt.subplots(len(groups), 2,
                             figsize=(16, 3.5 * len(groups)), layout="constrained")
    positions = np.arange(len(LABELS))

    for row_index, (group_name, group_key) in enumerate(groups):
        by_label = {}
        for row in rows:
            result = measurements(row, group_key)
            if result is not None:
                by_label[label(row)] = result
        missing = set(LABELS) - set(by_label)
        if missing:
            raise ValueError(f"Missing results for {group_name}: {sorted(missing)}")

        for column_index, (values, unit) in enumerate((
            ([by_label[name][0] for name in LABELS], "Execution time (s)"),
            ([by_label[name][1] for name in LABELS], "Peak RSS (MiB)"),
        )):
            axis = axes[row_index, column_index]
            bars = axis.barh(positions, values, color=COLORS, height=0.7)
            axis.invert_yaxis()
            axis.set_yticks(positions, LABELS if column_index == 0 else [""] * len(LABELS))
            axis.set_xlim(0, max(values) * 1.23)
            axis.set_xlabel(unit)
            axis.set_title(f"{group_name}  ·  {unit}", loc="left", fontweight="bold")
            axis.grid(axis="x", color="#e2e8f0", linewidth=0.7)
            axis.set_axisbelow(True)
            axis.tick_params(axis="y", length=0)
            axis.spines[["top", "right", "left"]].set_visible(False)
            for bar, value in zip(bars, values):
                axis.text(value + max(values) * 0.012,
                          bar.get_y() + bar.get_height() / 2,
                          f"{value:,.1f}" if column_index == 1 else f"{value:.3g}",
                          va="center", fontsize=8)

    fig.suptitle(title, fontsize=18, fontweight="bold")
    output_path.parent.mkdir(exist_ok=True)
    fig.savefig(output_path, dpi=180, facecolor="white")
    plt.close(fig)
    print(output_path)


def main(workload=None):
    if workload is None and not any(source.is_file() for source in (
        SOURCE, NETWORK_SOURCE, PREPROCESS_SOURCE, DB_SOURCE
    )):
        raise SystemExit("No benchmark results found. Run a benchmark first.")

    if workload in (None, "matrix"):
        if SOURCE.is_file():
            plot_matrix()
        else:
            print(f"Skipping matrix multiplication: no results at {SOURCE}")

    if workload in (None, "network"):
        if NETWORK_SOURCE.is_file():
            plot_network()
        else:
            print(f"Skipping networking requests: no results at {NETWORK_SOURCE}")

    if workload in (None, "preprocess"):
        if PREPROCESS_SOURCE.is_file():
            plot_groups(
                "Data preprocessing", PREPROCESS_SOURCE, PREPROCESS_OUTPUT,
                (("Boston", "boston"), ("Quake", "quake"),
                 ("Diamonds", "diamonds"), ("Taxi", "taxi")),
                lambda row, key: (float(row[f"{key}_seconds"]),
                                  float(row[f"{key}_peak_memory_mib"])),
            )
        else:
            print(f"Skipping data preprocessing: no results at {PREPROCESS_SOURCE}")

    if workload in (None, "db"):
        if DB_SOURCE.is_file():
            plot_groups(
                "Database queries", DB_SOURCE, DB_OUTPUT,
                (("1,000 rows", "1000"), ("5,000 rows", "5000"),
                 ("10,000 rows", "10000")),
                lambda row, key: (float(row["seconds"]), float(row["peak_memory_mib"]))
                if row["row_count"] == key else None,
            )
        else:
            print(f"Skipping database queries: no results at {DB_SOURCE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plot available benchmark results.")
    parser.add_argument(
        "workload", nargs="?", choices=("preprocess", "matrix", "network", "db"),
        help="plot one workload (default: all available workloads)",
    )
    main(parser.parse_args().workload)
