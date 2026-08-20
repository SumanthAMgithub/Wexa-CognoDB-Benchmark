import os
import csv
import time
from pathlib import Path

from neo4j import GraphDatabase


# ============================================================
# CONFIGURATION
# ============================================================

URI = os.getenv("COGNODB_URI")
PASSWORD = os.getenv("COGNODB_PASSWORD")
USERNAME = "cognodb"

CSV_FILE = Path(
    "datasets/processed/pokec_benchmark.csv"
)

# Smaller batches for CognoDB
BATCH_SIZE = 1000


# ============================================================
# CHECK CONFIGURATION
# ============================================================

if not URI:
    raise RuntimeError("COGNODB_URI is not configured.")

if not PASSWORD:
    raise RuntimeError("COGNODB_PASSWORD is not configured.")


print("===================================")
print("CognoDB Configuration")
print("===================================")
print("URI:", URI)
print("Username:", USERNAME)
print("Password loaded:", bool(PASSWORD))
print("Dataset:", CSV_FILE)
print("Batch size:", BATCH_SIZE)
print()


# ============================================================
# DRIVER
# ============================================================

driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)


# ============================================================
# LOAD BATCH
# ============================================================

def load_batch(tx, rows):

    query = """
    UNWIND $rows AS row

    MERGE (source:User {id: row.source})
    MERGE (target:User {id: row.target})

    MERGE (source)-[:FOLLOWS]->(target)
    """

    result = tx.run(
        query,
        rows=rows
    )

    result.consume()


# ============================================================
# COUNT DATABASE
# ============================================================

def get_counts():

    with driver.session() as session:

        node_result = session.run(
            """
            MATCH (u:User)
            RETURN count(u) AS count
            """
        ).single()

        relationship_result = session.run(
            """
            MATCH ()-[r:FOLLOWS]->()
            RETURN count(r) AS count
            """
        ).single()

        return (
            node_result["count"],
            relationship_result["count"]
        )


# ============================================================
# LOAD DATA
# ============================================================

def load_data():

    print("===================================")
    print("Loading CognoDB Dataset")
    print("===================================")
    print()

    total_sent = 0
    batch_number = 0
    batch = []

    start_time = time.perf_counter()

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            batch.append({
                "source": int(row["source"]),
                "target": int(row["target"])
            })

            if len(batch) == BATCH_SIZE:

                batch_number += 1

                with driver.session() as session:

                    session.execute_write(
                        load_batch,
                        batch
                    )

                total_sent += len(batch)

                # Verify every 10,000 relationships
                if total_sent % 10000 == 0:

                    nodes, relationships = get_counts()

                    print(
                        f"Sent: {total_sent:,} | "
                        f"Stored relationships: "
                        f"{relationships:,} | "
                        f"Nodes: {nodes:,}"
                    )

                    if relationships != total_sent:

                        print()
                        print("WARNING!")
                        print(
                            "Stored relationship count does "
                            "not match sent count."
                        )
                        print(
                            f"Sent: {total_sent:,}"
                        )
                        print(
                            f"Stored: {relationships:,}"
                        )

                        return False

                batch = []

        # Remaining rows
        if batch:

            with driver.session() as session:

                session.execute_write(
                    load_batch,
                    batch
                )

            total_sent += len(batch)

    elapsed = time.perf_counter() - start_time

    print()
    print("===================================")
    print("Loading Completed")
    print("===================================")

    nodes, relationships = get_counts()

    print(f"Rows sent: {total_sent:,}")
    print(f"Nodes stored: {nodes:,}")
    print(
        f"Relationships stored: "
        f"{relationships:,}"
    )
    print(f"Load time: {elapsed:.2f} seconds")

    if elapsed > 0:

        print(
            "Relationship throughput: "
            f"{relationships / elapsed:.2f} "
            "relationships/sec"
        )

    print()

    if (
        relationships == 100000
        and nodes == 49683
    ):
        print(
            "SUCCESS: CognoDB dataset "
            "verified!"
        )

        return True

    print("WARNING: Dataset counts do not match.")

    return False


# ============================================================
# MAIN
# ============================================================

def main():

    try:

        print("Testing CognoDB connection...")

        driver.verify_connectivity()

        print(
            "Successfully connected to CognoDB!"
        )

        print()

        initial_nodes, initial_relationships = (
            get_counts()
        )

        print(
            f"Initial nodes: "
            f"{initial_nodes:,}"
        )

        print(
            f"Initial relationships: "
            f"{initial_relationships:,}"
        )

        print()

        if (
            initial_nodes != 0
            or initial_relationships != 0
        ):

            print(
                "ERROR: CognoDB is not empty."
            )

            print(
                "Clear the database before "
                "running this loader."
            )

            return

        load_data()

    finally:

        driver.close()

        print()
        print("CognoDB connection closed.")


if __name__ == "__main__":
    main()