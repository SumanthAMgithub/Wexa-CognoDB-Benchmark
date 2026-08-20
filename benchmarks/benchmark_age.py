import time
import statistics
import psycopg2

from age_queries import QUERIES


HOST = "localhost"
PORT = 5433
DATABASE = "age"
USERNAME = "postgres"
PASSWORD = "wexa_age_password"

GRAPH_NAME = "pokec"

USER_ID = 1

WARMUP_RUNS = 20
MEASURED_RUNS = 100


def connect():

    connection = psycopg2.connect(
        host=HOST,
        port=PORT,
        database=DATABASE,
        user=USERNAME,
        password=PASSWORD
    )

    connection.autocommit = True

    cursor = connection.cursor()

    cursor.execute("LOAD 'age';")

    cursor.execute(
        "SET search_path = ag_catalog, public;"
    )

    cursor.close()

    return connection


def run_query(cursor, query):

    start = time.perf_counter()

    cursor.execute(query)

    cursor.fetchall()

    end = time.perf_counter()

    return (end - start) * 1000


def percentile(values, p):

    values = sorted(values)

    index = int(
        (p / 100) * (len(values) - 1)
    )

    return values[index]


def benchmark_query(cursor, name, query):

    print()
    print(f"Benchmarking: {name}")

    print(
        f"Warm-up: {WARMUP_RUNS} runs"
    )

    for _ in range(WARMUP_RUNS):

        run_query(
            cursor,
            query
        )

    print(
        f"Measurement: {MEASURED_RUNS} runs"
    )

    latencies = []

    for _ in range(MEASURED_RUNS):

        latency = run_query(
            cursor,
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
        "Apache AGE Benchmark"
    )

    print(
        "==================================="
    )

    print(
        f"Host: {HOST}"
    )

    print(
        f"Port: {PORT}"
    )

    print(
        f"Database: {DATABASE}"
    )

    print(
        f"Graph: {GRAPH_NAME}"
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

    connection = connect()

    print(
        "Successfully connected to Apache AGE!"
    )

    results = []

    try:

        cursor = connection.cursor()

        for name, query in QUERIES.items():

            result = benchmark_query(
                cursor,
                name,
                query
            )

            results.append(result)

        cursor.close()

    finally:

        connection.close()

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