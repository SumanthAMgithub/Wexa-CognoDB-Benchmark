import os
import time
import statistics

from neo4j import GraphDatabase


from benchmark_queries import QUERIES


# ==============================
# Configuration
# ==============================

URI = os.getenv("COGNODB_URI")
PASSWORD = os.getenv("COGNODB_PASSWORD")

USERNAME = "cognodb"

USER_ID = 1

WARMUP_RUNS = 20
MEASURED_RUNS = 100


# ==============================
# Connect to CognoDB
# ==============================

def connect():

    if not URI:
        raise RuntimeError(
            "COGNODB_URI is not configured"
        )

    if not PASSWORD:
        raise RuntimeError(
            "COGNODB_PASSWORD is not configured"
        )

    driver = GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )

    driver.verify_connectivity()

    return driver


# ==============================
# Run one query
# ==============================

def run_query(session, query_name, query):

    start = time.perf_counter()

    result = session.run(
        query,
        user_id=USER_ID
    )

    # IMPORTANT:
    # Consume the complete result so
    # network/database execution is included.
    result.consume()

    end = time.perf_counter()

    return (end - start) * 1000


# ==============================
# Percentile
# ==============================

def percentile(values, p):

    values = sorted(values)

    index = int(
        (p / 100) * (len(values) - 1)
    )

    return values[index]


# ==============================
# Benchmark one query
# ==============================

def benchmark_query(
    session,
    name,
    query
):

    print()
    print(
        f"Benchmarking: {name}"
    )

    # --------------------------
    # Warm-up
    # --------------------------

    print(
        f"Warm-up: {WARMUP_RUNS} runs"
    )

    for _ in range(WARMUP_RUNS):

        run_query(
            session,
            name,
            query
        )

    # --------------------------
    # Measurement
    # --------------------------

    print(
        f"Measurement: {MEASURED_RUNS} runs"
    )

    latencies = []

    for i in range(MEASURED_RUNS):

        latency = run_query(
            session,
            name,
            query
        )

        latencies.append(latency)

    # --------------------------
    # Statistics
    # --------------------------

    p50 = percentile(
        latencies,
        50
    )

    p95 = percentile(
        latencies,
        95
    )

    average = statistics.mean(
        latencies
    )

    minimum = min(
        latencies
    )

    maximum = max(
        latencies
    )

    print(
        f"p50:     {p50:.3f} ms"
    )

    print(
        f"p95:     {p95:.3f} ms"
    )

    print(
        f"Average: {average:.3f} ms"
    )

    print(
        f"Min:     {minimum:.3f} ms"
    )

    print(
        f"Max:     {maximum:.3f} ms"
    )

    return {
        "query": name,
        "p50_ms": p50,
        "p95_ms": p95,
        "average_ms": average,
        "min_ms": minimum,
        "max_ms": maximum,
    }


# ==============================
# Main
# ==============================

def main():

    print(
        "==================================="
    )

    print(
        "CognoDB Benchmark"
    )

    print(
        "==================================="
    )

    print(
        f"Database URI: {URI}"
    )

    print(
        f"User ID: {USER_ID}"
    )

    print(
        f"Warm-up runs: {WARMUP_RUNS}"
    )

    print(
        f"Measured runs: {MEASURED_RUNS}"
    )

    print()

    driver = connect()

    print(
        "Successfully connected to CognoDB!"
    )

    results = []

    try:

        with driver.session() as session:

            for name, query in QUERIES.items():

                result = benchmark_query(
                    session,
                    name,
                    query
                )

                results.append(result)

    finally:

        driver.close()

    print()
    print(
        "==================================="
    )

    print(
        "FINAL RESULTS"
    )

    print(
        "==================================="
    )

    for result in results:

        print(
            f"{result['query']:15}"
            f" p50={result['p50_ms']:.3f} ms"
            f" p95={result['p95_ms']:.3f} ms"
        )


if __name__ == "__main__":

    main()