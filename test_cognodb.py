import os
from neo4j import GraphDatabase

URI = os.getenv("COGNODB_URI")
PASSWORD = os.getenv("COGNODB_PASSWORD")

print("URI:", repr(URI))

driver = GraphDatabase.driver(
    URI,
    auth=("cognodb", PASSWORD)
)

driver.verify_connectivity()

print("Successfully connected to CognoDB!")

driver.close()