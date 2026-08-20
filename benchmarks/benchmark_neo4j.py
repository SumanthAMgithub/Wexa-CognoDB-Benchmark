import os
import time
import statistics

from neo4j import GraphDatabase

from benchmark_queries import QUERIES


URI = os.getenv("NEO4J_URI")
PASSWORD = os.getenv("NEO4J_PASSWORD")

USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

USER_ID = 1

WARMUP_RUNS = 20
MEASURED_RUNS = 100


def connect():

    if not URI:
        raise RuntimeError(
            "NEO4J_URI is not configured"
        )

    if not PASSWORD:
        raise RuntimeError(
            "NEO4J_PASSWORD is not configured"
        )

    driver = GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )

    driver.verify_connectivity()

    return driver


def run_query(session, query):

    start = time.perf_counter()

    result = session.run(
        query,
        user_id=USER_ID
    )

    result.consume()

    end = time.perf_counter()

    return (end - start) * 1000


def percentile(values, p):

    values = sorted(values)

    index = int(
        (p / 100) * (len(values) - 1)
    )

    return values[index]


def benchmark_query(session, name, query):

    print()
    print(f"Benchmarking: {name}")

    print(
        f"Warm-up: {WARMUP_RUNS} runs"
    )

    for _ in range(WARMUP_RUNS):

        run_query(
            session,
            query
        )

    print(
        f"Measurement: {MEASURED_RUNS} runs"
    )

    latencies = []

    for _ in range(MEASURED_RUNS):

        latency = run_query(
            session,
            query
        )

        latencies.append(latency)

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

    minimum = min(latencies)
    maximum = max(latencies)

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


def main():

    print(
        "==================================="
    )

    print(
        "Neo4j Benchmark"
    )

    print(
        "==================================="
    )

    print(
        f"Database URI: {URI}"
    )

    print(
        f"Database: {DATABASE}"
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
        "Successfully connected to Neo4j!"
    )

    results = []

    try:

        with driver.session(
            database=DATABASE
        ) as session:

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