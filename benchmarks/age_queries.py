QUERIES = {

    "point_lookup": """
        SELECT *
        FROM cypher(
            'pokec',
            $$
            MATCH (u:User {id: 1})
            RETURN u
            $$
        ) AS (user_data agtype);
    """,

    "one_hop": """
        SELECT *
        FROM cypher(
            'pokec',
            $$
            MATCH (u:User {id: 1})-[:FOLLOWS]->(v:User)
            RETURN v
            $$
        ) AS (user_data agtype);
    """,

    "two_hop": """
        SELECT *
        FROM cypher(
            'pokec',
            $$
            MATCH (u:User {id: 1})
                  -[:FOLLOWS]->(v:User)
                  -[:FOLLOWS]->(w:User)
            RETURN w
            $$
        ) AS (user_data agtype);
    """,

    "three_hop": """
        SELECT *
        FROM cypher(
            'pokec',
            $$
            MATCH (u:User {id: 1})
                  -[:FOLLOWS]->(v:User)
                  -[:FOLLOWS]->(w:User)
                  -[:FOLLOWS]->(x:User)
            RETURN x
            $$
        ) AS (user_data agtype);
    """,

    "aggregation": """
        SELECT *
        FROM cypher(
            'pokec',
            $$
            MATCH ()-[r:FOLLOWS]->()
            RETURN count(r)
            $$
        ) AS (relationship_count agtype);
    """
}