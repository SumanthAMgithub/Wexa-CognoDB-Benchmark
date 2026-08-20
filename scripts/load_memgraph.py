import os
import csv
import time
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("MEMGRAPH_URI")
USERNAME = os.getenv("MEMGRAPH_USERNAME")
PASSWORD = os.getenv("MEMGRAPH_PASSWORD")

DATASET = "datasets/processed/pokec_benchmark.csv"
BATCH_SIZE = 1000


def get_driver():
    if not URI:
        raise RuntimeError("MEMGRAPH_URI is not configured")

    if not PASSWORD:
        raise RuntimeError("MEMGRAPH_PASSWORD is not configured")

    return GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )


def clear_database(driver):
    print("\nClearing existing Memgraph data...")

    with driver.session() as session:
        session.run(
            """
            MATCH (n)
            DETACH DELETE n
            """
        ).consume()

    print("Memgraph database cleared.")


def get_counts(driver):
    with driver.session() as session:
        nodes = session.run(
            "MATCH (n) RETURN count(n) AS count"
        ).single()["count"]

        relationships = session.run(
            "MATCH ()-[r]->() RETURN count(r) AS count"
        ).single()["count"]

    return nodes, relationships


def load_batch(tx, rows):
    query = """
    UNWIND $rows AS row

    MERGE (a:User {id: row.source})
    MERGE (b:User {id: row.target})

    MERGE (a)-[:FOLLOWS]->(b)
    """

    tx.run(query, rows=rows).consume()


def load_dataset(driver):
    print("\n===================================")
    print("Loading Memgraph Dataset")
    print("===================================")

    print("Dataset:", DATASET)
    print("Batch size:", BATCH_SIZE)

    start_time = time.time()

    batch = []
    total_sent = 0

    with open(DATASET, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        print("CSV columns:", reader.fieldnames)

        for row in reader:

            # Support common column names
            if "source" in row and "target" in row:
                source = row["source"]
                target = row["target"]

            elif "src" in row and "dst" in row:
                source = row["src"]
                target = row["dst"]

            else:
                raise RuntimeError(
                    f"Could not find source/target columns. "
                    f"Found: {reader.fieldnames}"
                )

            batch.append({
                "source": int(source),
                "target": int(target)
            })

            if len(batch) >= BATCH_SIZE:

                with driver.session() as session:
                    session.execute_write(
                        load_batch,
                        batch
                    )

                total_sent += len(batch)

                if total_sent % 10000 == 0:
                    nodes, relationships = get_counts(driver)

                    print(
                        f"Sent: {total_sent:,} | "
                        f"Stored relationships: {relationships:,} | "
                        f"Nodes: {nodes:,}"
                    )

                batch = []

        # Load remaining rows
        if batch:

            with driver.session() as session:
                session.execute_write(
                    load_batch,
                    batch
                )

            total_sent += len(batch)

    end_time = time.time()

    elapsed = end_time - start_time

    nodes, relationships = get_counts(driver)

    print("\n===================================")
    print("Memgraph Loading Completed")
    print("===================================")

    print(f"Rows sent: {total_sent:,}")
    print(f"Nodes stored: {nodes:,}")
    print(f"Relationships stored: {relationships:,}")
    print(f"Load time: {elapsed:.2f} seconds")

    if elapsed > 0:
        throughput = relationships / elapsed
        print(
            f"Relationship throughput: "
            f"{throughput:.2f} relationships/sec"
        )

    return nodes, relationships


def main():

    print("===================================")
    print("Memgraph Configuration")
    print("===================================")

    print("URI:", URI)
    print("Username:", USERNAME)
    print("Password loaded:", bool(PASSWORD))

    if not URI:
        raise RuntimeError("MEMGRAPH_URI is not configured")

    if not PASSWORD:
        raise RuntimeError("MEMGRAPH_PASSWORD is not configured")

    if not os.path.exists(DATASET):
        raise FileNotFoundError(
            f"Dataset not found: {DATASET}"
        )

    driver = get_driver()

    try:

        print("\nTesting Memgraph connection...")

        driver.verify_connectivity()

        print("Successfully connected to Memgraph!")

        initial_nodes, initial_relationships = get_counts(driver)

        print("\nInitial nodes:", initial_nodes)
        print("Initial relationships:", initial_relationships)

        # Make sure the database is clean
        if initial_nodes > 0 or initial_relationships > 0:
            clear_database(driver)

        load_dataset(driver)

        final_nodes, final_relationships = get_counts(driver)

        print("\n===================================")
        print("Final Verification")
        print("===================================")

        print("Nodes:", final_nodes)
        print("Relationships:", final_relationships)

        if final_relationships == 100000:
            print("\nSUCCESS: Memgraph dataset verified!")
        else:
            print(
                "\nWARNING: Expected 100,000 relationships."
            )

    finally:
        driver.close()
        print("\nMemgraph connection closed.")


if __name__ == "__main__":
    main()