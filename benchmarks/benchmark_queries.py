# benchmark_queries.py

# Common logical queries for the Wexa CognoDB benchmark.
# These queries will later be adapted for each database.


POINT_LOOKUP = """
MATCH (u:User {id: $user_id})
RETURN u.id AS id
"""


ONE_HOP = """
MATCH (u:User {id: $user_id})-[:FOLLOWS]->(v)
RETURN v.id AS id
"""


TWO_HOP = """
MATCH (u:User {id: $user_id})
      -[:FOLLOWS]->()
      -[:FOLLOWS]->(v)
RETURN v.id AS id
"""


THREE_HOP = """
MATCH (u:User {id: $user_id})
      -[:FOLLOWS]->()
      -[:FOLLOWS]->()
      -[:FOLLOWS]->(v)
RETURN v.id AS id
"""


AGGREGATION = """
MATCH ()-[r:FOLLOWS]->()
RETURN count(r) AS total
"""


QUERIES = {
    "point_lookup": POINT_LOOKUP,
    "one_hop": ONE_HOP,
    "two_hop": TWO_HOP,
    "three_hop": THREE_HOP,
    "aggregation": AGGREGATION,
}


if __name__ == "__main__":

    print("Benchmark Queries")
    print("=================")

    for name in QUERIES:
        print("-", name)