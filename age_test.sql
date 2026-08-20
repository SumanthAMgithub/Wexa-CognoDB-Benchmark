LOAD 'age';

SET search_path = ag_catalog, public;

SELECT *
FROM cypher('pokec', $$
    MATCH (n)
    RETURN n
    LIMIT 1
$$) AS (node agtype);