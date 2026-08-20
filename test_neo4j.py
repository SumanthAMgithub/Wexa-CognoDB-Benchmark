import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

# Load the credentials downloaded from Neo4j Aura
credentials_file = r"C:\Users\ADMIN\Downloads\Neo4j-5e9ae607-Created-2026-08-19.txt"

load_dotenv(credentials_file)

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE")

print("URI:", URI)
print("Username:", USERNAME)
print("Database:", DATABASE)

driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)

try:
    driver.verify_connectivity()
    print("Successfully connected to Neo4j!")

    with driver.session(database=DATABASE) as session:
        result = session.run("RETURN 1 AS test")
        record = result.single()

        print("Query result:", record["test"])

finally:
    driver.close()