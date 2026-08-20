import os
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

from neo4j import GraphDatabase
import psycopg2


# ============================================================
# SETTINGS
# ============================================================

CONCURRENCY_LEVELS = [1, 5, 10, 25, 50]

REQUESTS_PER_WORKER = 20

USER_ID = 1


# ============================================================
# COGNODB / NEO4J / MEMGRAPH CONNECTIONS
# ============================================================

def get_bolt_config(database):
    """
    Get connection configuration for Bolt-based databases.
    """

    if database == "cognodb":

        return (
            os.getenv("COGNODB_URI"),
            "cognodb",
            os.getenv("COGNODB_PASSWORD")
        )

    if database == "neo4j":

        return (
            os.getenv("NEO4J_URI"),
            os.getenv("NEO4J_USERNAME", "neo4j"),
            os.getenv("NEO4J_PASSWORD")
        )

    if database == "memgraph":

        return (
            os.getenv("MEMGRAPH_URI"),
            os.getenv("MEMGRAPH_USERNAME"),
            os.getenv("MEMGRAPH_PASSWORD")
        )

    raise ValueError(
        f"Unknown database: {database}"
    )


def create_bolt_driver(database):

    uri, username, password = get_bolt_config(
        database
    )

    if not uri:
        raise RuntimeError(
            f"{database.upper()}_URI is not configured"
        )

    if not password:
        raise RuntimeError(
            f"{database.upper()}_PASSWORD is not configured"
        )

    driver = GraphDatabase.driver(
        uri,
        auth=(username, password)
    )

    driver.verify_connectivity()

    return driver


# ============================================================
# QUERIES
# ============================================================

BOLT_QUERY = """
MATCH (u:User {id: $user_id})
RETURN u
"""


AGE_QUERY = """
SELECT *
FROM cypher(
    'pokec',
    $$
    MATCH (u:User {id: 1})
    RETURN u
    $$
) AS (user_data agtype);
"""


# ============================================================
# BOLT REQUEST
# ============================================================

def bolt_request(driver):

    start = time.perf_counter()

    try:

        with driver.session() as session:

            result = session.run(
                BOLT_QUERY,
                user_id=USER_ID
            )

            result.consume()

        success = True

    except Exception:

        success = False

    end = time.perf_counter()

    latency = (end - start) * 1000

    return latency, success


# ============================================================
# AGE CONNECTION
# ============================================================

def create_age_connection():

    connection = psycopg2.connect(
        host="localhost",
        port=5433,
        database="age",
        user="postgres",
        password="wexa_age_password"
    )

    connection.autocommit = True

    with connection.cursor() as cursor:

        cursor.execute(
            "LOAD 'age';"
        )

        cursor.execute(
            "SET search_path = ag_catalog, public;"
        )

    return connection


def age_request():

    start = time.perf_counter()

    connection = None

    try:

        connection = create_age_connection()

        with connection.cursor() as cursor:

            cursor.execute(
                AGE_QUERY
            )

            cursor.fetchall()

        success = True

    except Exception:

        success = False

    finally:

        if connection:

            connection.close()

    end = time.perf_counter()

    latency = (end - start) * 1000

    return latency, success


# ============================================================
# BOLT CONCURRENCY TEST
# ============================================================

def benchmark_bolt(database, concurrency):

    driver = create_bolt_driver(
        database
    )

    total_requests = (
        concurrency * REQUESTS_PER_WORKER
    )

    latencies = []

    successful = 0
    failed = 0

    start_time = time.perf_counter()

    with ThreadPoolExecutor(
        max_workers=concurrency
    ) as executor:

        futures = []

        for _ in range(total_requests):

            futures.append(
                executor.submit(
                    bolt_request,
                    driver
                )
            )

        for future in as_completed(
            futures
        ):

            latency, success = future.result()

            latencies.append(
                latency
            )

            if success:

                successful += 1

            else:

                failed += 1

    end_time = time.perf_counter()

    driver.close()

    total_time = end_time - start_time

    return calculate_results(
        database,
        concurrency,
        total_requests,
        successful,
        failed,
        latencies,
        total_time
    )


# ============================================================
# AGE CONCURRENCY TEST
# ============================================================

def benchmark_age(concurrency):

    total_requests = (
        concurrency * REQUESTS_PER_WORKER
    )

    latencies = []

    successful = 0
    failed = 0

    start_time = time.perf_counter()

    with ThreadPoolExecutor(
        max_workers=concurrency
    ) as executor:

        futures = []

        for _ in range(total_requests):

            futures.append(
                executor.submit(
                    age_request
                )
            )

        for future in as_completed(
            futures
        ):

            latency, success = future.result()

            latencies.append(
                latency
            )

            if success:

                successful += 1

            else:

                failed += 1

    end_time = time.perf_counter()

    total_time = end_time - start_time

    return calculate_results(
        "age",
        concurrency,
        total_requests,
        successful,
        failed,
        latencies,
        total_time
    )


# ============================================================
# CALCULATE RESULTS
# ============================================================

def calculate_results(
    database,
    concurrency,
    total_requests,
    successful,
    failed,
    latencies,
    total_time
):

    sorted_latencies = sorted(
        latencies
    )

    if sorted_latencies:

        p50 = sorted_latencies[
            int(0.50 * (len(sorted_latencies) - 1))
        ]

        p95 = sorted_latencies[
            int(0.95 * (len(sorted_latencies) - 1))
        ]

        average = statistics.mean(
            sorted_latencies
        )

    else:

        p50 = 0
        p95 = 0
        average = 0

    throughput = (
        successful / total_time
        if total_time > 0
        else 0
    )

    return {
        "database": database,
        "concurrency": concurrency,
        "total_requests": total_requests,
        "successful": successful,
        "failed": failed,
        "throughput": throughput,
        "average_ms": average,
        "p50_ms": p50,
        "p95_ms": p95,
        "total_time": total_time
    }


# ============================================================
# PRINT RESULT
# ============================================================

def print_result(result):

    print(
        f"Concurrency: {result['concurrency']}"
    )

    print(
        f"Requests:    {result['total_requests']}"
    )

    print(
        f"Successful:  {result['successful']}"
    )

    print(
        f"Failed:      {result['failed']}"
    )

    print(
        f"Throughput:  "
        f"{result['throughput']:.2f} req/sec"
    )

    print(
        f"Average:     "
        f"{result['average_ms']:.3f} ms"
    )

    print(
        f"p50:         "
        f"{result['p50_ms']:.3f} ms"
    )

    print(
        f"p95:         "
        f"{result['p95_ms']:.3f} ms"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "==================================="
    )

    print(
        "Graph Database Concurrency Benchmark"
    )

    print(
        "==================================="
    )

    print(
        f"Concurrency levels: "
        f"{CONCURRENCY_LEVELS}"
    )

    print(
        f"Requests per worker: "
        f"{REQUESTS_PER_WORKER}"
    )

    print()

    databases = [
        "cognodb",
        "neo4j",
        "memgraph"
    ]

    all_results = []

    # --------------------------------------------------------
    # BOLT DATABASES
    # --------------------------------------------------------

    for database in databases:

        print()
        print(
            "==================================="
        )

        print(
            f"{database.upper()} CONCURRENCY"
        )

        print(
            "==================================="
        )

        for concurrency in CONCURRENCY_LEVELS:

            print()
            print(
                f"Running {concurrency} "
                f"concurrent workers..."
            )

            try:

                result = benchmark_bolt(
                    database,
                    concurrency
                )

                print_result(
                    result
                )

                all_results.append(
                    result
                )

            except Exception as e:

                print(
                    f"ERROR: {e}"
                )

    # --------------------------------------------------------
    # AGE
    # --------------------------------------------------------

    print()
    print(
        "==================================="
    )

    print(
        "APACHE AGE CONCURRENCY"
    )

    print(
        "==================================="
    )

    for concurrency in CONCURRENCY_LEVELS:

        print()
        print(
            f"Running {concurrency} "
            f"concurrent workers..."
        )

        try:

            result = benchmark_age(
                concurrency
            )

            print_result(
                result
            )

            all_results.append(
                result
            )

        except Exception as e:

            print(
                f"ERROR: {e}"
            )

    # --------------------------------------------------------
    # FINAL
    # --------------------------------------------------------

    print()
    print(
        "==================================="
    )

    print(
        "CONCURRENCY BENCHMARK COMPLETED"
    )

    print(
        "==================================="
    )

    for result in all_results:

        print(
            f"{result['database']:10} "
            f"C={result['concurrency']:2} "
            f"throughput="
            f"{result['throughput']:.2f} "
            f"req/s "
            f"p50="
            f"{result['p50_ms']:.2f} ms "
            f"p95="
            f"{result['p95_ms']:.2f} ms"
        )


if __name__ == "__main__":

    main()