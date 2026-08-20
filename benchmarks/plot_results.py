import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

RESULTS_DIR = Path("results")
CHARTS_DIR = RESULTS_DIR / "charts"

CHARTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# LOAD DATA
# ============================================================

single_file = RESULTS_DIR / "single_query_results.csv"
concurrency_file = RESULTS_DIR / "concurrency_results.csv"

print("Loading benchmark results...")

single = pd.read_csv(single_file)
concurrency = pd.read_csv(concurrency_file)

print("Single-query rows:", len(single))
print("Concurrency rows:", len(concurrency))


# ============================================================
# HELPER
# ============================================================

def save_chart(filename):
    path = CHARTS_DIR / filename
    plt.tight_layout()
    plt.savefig(path, dpi=300)
    plt.close()
    print("Created:", path)


# ============================================================
# 1. SINGLE QUERY P50
# ============================================================

plt.figure(figsize=(10, 6))

for database in single["database"].unique():

    data = single[
        single["database"] == database
    ]

    plt.plot(
        data["query"],
        data["p50_ms"],
        marker="o",
        label=database
    )

plt.title(
    "Single-Query Benchmark - p50 Latency"
)

plt.xlabel("Query Type")
plt.ylabel("p50 Latency (ms)")

plt.xticks(rotation=30)

plt.legend()

save_chart(
    "single_query_p50.png"
)


# ============================================================
# 2. SINGLE QUERY P95
# ============================================================

plt.figure(figsize=(10, 6))

for database in single["database"].unique():

    data = single[
        single["database"] == database
    ]

    plt.plot(
        data["query"],
        data["p95_ms"],
        marker="o",
        label=database
    )

plt.title(
    "Single-Query Benchmark - p95 Latency"
)

plt.xlabel("Query Type")
plt.ylabel("p95 Latency (ms)")

plt.xticks(rotation=30)

plt.legend()

save_chart(
    "single_query_p95.png"
)


# ============================================================
# 3. CONCURRENCY VS THROUGHPUT
# ============================================================

plt.figure(figsize=(10, 6))

for database in concurrency["database"].unique():

    data = concurrency[
        concurrency["database"] == database
    ].sort_values("concurrency")

    plt.plot(
        data["concurrency"],
        data["throughput"],
        marker="o",
        label=database
    )

plt.title(
    "Concurrency vs Throughput"
)

plt.xlabel(
    "Concurrent Workers"
)

plt.ylabel(
    "Throughput (requests/sec)"
)

plt.legend()

save_chart(
    "concurrency_throughput.png"
)


# ============================================================
# 4. CONCURRENCY VS P50
# ============================================================

plt.figure(figsize=(10, 6))

for database in concurrency["database"].unique():

    data = concurrency[
        concurrency["database"] == database
    ].sort_values("concurrency")

    plt.plot(
        data["concurrency"],
        data["p50_ms"],
        marker="o",
        label=database
    )

plt.title(
    "Concurrency vs p50 Latency"
)

plt.xlabel(
    "Concurrent Workers"
)

plt.ylabel(
    "p50 Latency (ms)"
)

plt.legend()

save_chart(
    "concurrency_p50.png"
)


# ============================================================
# 5. CONCURRENCY VS P95
# ============================================================

plt.figure(figsize=(10, 6))

for database in concurrency["database"].unique():

    data = concurrency[
        concurrency["database"] == database
    ].sort_values("concurrency")

    plt.plot(
        data["concurrency"],
        data["p95_ms"],
        marker="o",
        label=database
    )

plt.title(
    "Concurrency vs p95 Latency"
)

plt.xlabel(
    "Concurrent Workers"
)

plt.ylabel(
    "p95 Latency (ms)"
)

plt.legend()

save_chart(
    "concurrency_p95.png"
)


# ============================================================
# FINAL
# ============================================================

print()
print("===================================")
print("CHART GENERATION COMPLETED")
print("===================================")

print()
print("Charts saved in:")
print(CHARTS_DIR)