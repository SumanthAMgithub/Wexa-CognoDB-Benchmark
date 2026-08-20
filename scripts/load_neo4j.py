import csv
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


# ============================================================
# 1. LOAD NEO4J CREDENTIALS
# ============================================================

CREDENTIALS_FILE = r"C:\Users\ADMIN\Downloads\Neo4j-5e9ae607-Created-2026-08-19.txt"

load_dotenv(CREDENTIALS_FILE, override=True)

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE")


# ============================================================
# 2. DATASET
# ============================================================

CSV_FILE = Path("datasets/processed/pokec_benchmark.csv")

BATCH_SIZE = 5000


# ============================================================
# 3. CHECK CONFIGURATION
# ============================================================

print("===================================")
print("Neo4j Configuration")
print("===================================")
print("URI:", URI)
print("Username:", USERNAME)
print("Database:", DATABASE)
print("Password loaded:", bool(PASSWORD))
print()


if not URI:
    raise RuntimeError("NEO4J_URI was not loaded.")

if not USERNAME:
    raise RuntimeError("NEO4J_USERNAME was not loaded.")

if not PASSWORD:
    raise RuntimeError("NEO4J_PASSWORD was not loaded.")

if not DATABASE:
    raise RuntimeError("NEO4J_DATABASE was not loaded.")


# ============================================================
# 4. CREATE DRIVER
# ============================================================

driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)


# ============================================================
# 5. CREATE CONSTRAINT
# ============================================================

def create_constraint():

    print("Creating User ID constraint...")

    query = """
    CREATE CONSTRAINT user_id_unique IF NOT EXISTS
    FOR (u:User)
    REQUIRE u.id IS UNIQUE
    """

    with driver.session(database=DATABASE) as session:
        session.run(query).consume()

    print("Constraint created/verified.")
    print()


# ============================================================
# 6. LOAD ONE BATCH
# ============================================================

def load_batch(tx, rows):

    query = """
    UNWIND $rows AS row

    MERGE (source:User {id: row.source})
    MERGE (target:User {id: row.target})

    MERGE (source)-[:FOLLOWS]->(target)
    """

    tx.run(query, rows=rows).consume()


# ============================================================
# 7. LOAD DATASET
# ============================================================

def load_data():

    print("===================================")
    print("Loading Dataset")
    print("===================================")

    print("Dataset:", CSV_FILE)
    print("Batch size:", BATCH_SIZE)
    print()

    total_relationships = 0

    start_time = time.perf_counter()

    batch = []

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

            if len(batch) >= BATCH_SIZE:

                with driver.session(database=DATABASE) as session:

                    session.execute_write(
                        load_batch,
                        batch
                    )

                total_relationships += len(batch)

                print(
                    f"Loaded {total_relationships:,} relationships..."
                )

                batch = []

        # Remaining rows

        if batch:

            with driver.session(database=DATABASE) as session:

                session.execute_write(
                    load_batch,
                    batch
                )

            total_relationships += len(batch)

    end_time = time.perf_counter()

    elapsed = end_time - start_time

    print()
    print("===================================")
    print("Loading Completed")
    print("===================================")

    print(
        f"Relationships loaded: "
        f"{total_relationships:,}"
    )

    print(
        f"Load time: "
        f"{elapsed:.2f} seconds"
    )

    if elapsed > 0:

        relationship_throughput = (
            total_relationships / elapsed
        )

        print(
            f"Relationship throughput: "
            f"{relationship_throughput:.2f} relationships/sec"
        )

    print()


# ============================================================
# 8. VERIFY DATA
# ============================================================

def verify_data():

    print("===================================")
    print("Verifying Dataset")
    print("===================================")

    node_query = """
    MATCH (u:User)
    RETURN count(u) AS count
    """

    relationship_query = """
    MATCH ()-[r:FOLLOWS]->()
    RETURN count(r) AS count
    """

    with driver.session(database=DATABASE) as session:

        node_result = session.run(
            node_query
        ).single()

        relationship_result = session.run(
            relationship_query
        ).single()

    nodes = node_result["count"]

    relationships = relationship_result["count"]

    print(
        f"Nodes: {nodes:,}"
    )

    print(
        f"Relationships: {relationships:,}"
    )

    print()

    if relationships == 100000:
        print("SUCCESS: 100,000 relationships verified!")
    else:
        print("WARNING: Expected 100,000 relationships.")

# ============================================================
# 9. MAIN
# ============================================================

def main():

    print("===================================")
    print("Wexa CognoDB Benchmark")
    print("Neo4j Dataset Loader")
    print("===================================")
    print()

    try:

        print("Testing Neo4j connection...")

        driver.verify_connectivity()

        print(
            "Successfully connected to Neo4j!"
        )

        print()

        create_constraint()

        load_data()

        verify_data()

    finally:

        driver.close()

        print()
        print("Neo4j connection closed.")


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()