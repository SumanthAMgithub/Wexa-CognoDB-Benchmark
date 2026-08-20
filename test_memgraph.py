import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("MEMGRAPH_URI")
USERNAME = os.getenv("MEMGRAPH_USERNAME")
PASSWORD = os.getenv("MEMGRAPH_PASSWORD")
DATABASE = os.getenv("MEMGRAPH_DATABASE", "default")

print("===================================")
print("Memgraph Configuration")
print("===================================")
print("URI:", URI)
print("Username:", USERNAME)
print("Database:", DATABASE)
print("Password loaded:", bool(PASSWORD))

if not URI:
    raise RuntimeError("MEMGRAPH_URI is not configured")

if not PASSWORD:
    raise RuntimeError("MEMGRAPH_PASSWORD is not configured")

driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)

try:
    driver.verify_connectivity()
    print("\nSuccessfully connected to Memgraph!")

    with driver.session() as session:
        result = session.run("RETURN 1 AS test")
        print("Query result:", result.single()["test"])

finally:
    driver.close()