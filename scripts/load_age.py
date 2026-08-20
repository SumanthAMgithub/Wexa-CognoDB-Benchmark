import csv
import time
import psycopg2

DB_HOST = "localhost"
DB_PORT = 5433
DB_NAME = "age"
DB_USER = "postgres"
DB_PASSWORD = "wexa_age_password"

DATASET = "datasets/processed/pokec_benchmark.csv"

BATCH_SIZE = 100


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def setup_age(conn):

    with conn.cursor() as cur:

        cur.execute("LOAD 'age';")

        cur.execute(
            "SET search_path = ag_catalog, public;"
        )

        cur.execute(
            """
            SELECT count(*)
            FROM ag_catalog.ag_graph
            WHERE name = 'pokec';
            """
        )

        exists = cur.fetchone()[0]

        if exists == 0:
            cur.execute(
                "SELECT create_graph('pokec');"
            )
            print("Created AGE graph: pokec")
        else:
            print("AGE graph 'pokec' already exists.")

    conn.commit()


def clear_graph(conn):

    print("Clearing existing AGE graph...")

    with conn.cursor() as cur:

        cur.execute("LOAD 'age';")

        cur.execute(
            "SET search_path = ag_catalog, public;"
        )

        cur.execute(
            "SELECT drop_graph('pokec', true);"
        )

        cur.execute(
            "SELECT create_graph('pokec');"
        )

    conn.commit()

    print("AGE graph cleared.")


def load_batch(conn, rows):

    with conn.cursor() as cur:

        for source, target in rows:

            cypher_query = f"""
                MERGE (a:User {{id: {source}}})
                MERGE (b:User {{id: {target}}})
                CREATE (a)-[:FOLLOWS]->(b)
            """

            sql = f"""
                SELECT *
                FROM cypher(
                    'pokec',
                    $cypher$
                    {cypher_query}
                    $cypher$
                ) AS (result agtype);
            """

            cur.execute(sql)

    conn.commit()


def count_nodes(conn):

    with conn.cursor() as cur:

        cur.execute("LOAD 'age';")

        cur.execute(
            "SET search_path = ag_catalog, public;"
        )

        cur.execute(
            """
            SELECT *
            FROM cypher(
                'pokec',
                $cypher$
                MATCH (n:User)
                RETURN count(n)
                $cypher$
            ) AS (count agtype);
            """
        )

        result = cur.fetchone()[0]

        return int(str(result))


def count_relationships(conn):

    with conn.cursor() as cur:

        cur.execute("LOAD 'age';")

        cur.execute(
            "SET search_path = ag_catalog, public;"
        )

        cur.execute(
            """
            SELECT *
            FROM cypher(
                'pokec',
                $cypher$
                MATCH ()-[r:FOLLOWS]->()
                RETURN count(r)
                $cypher$
            ) AS (count agtype);
            """
        )

        result = cur.fetchone()[0]

        return int(str(result))


def load_dataset(conn):

    print()
    print("===================================")
    print("Apache AGE Dataset Loading")
    print("===================================")

    print("Dataset:", DATASET)
    print("Batch size:", BATCH_SIZE)

    total = 0

    start_time = time.perf_counter()

    with open(
        DATASET,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        print(
            "CSV columns:",
            reader.fieldnames
        )

        batch = []

        for row in reader:

            source = int(row["source"])
            target = int(row["target"])

            batch.append(
                (source, target)
            )

            if len(batch) >= BATCH_SIZE:

                load_batch(
                    conn,
                    batch
                )

                total += len(batch)

                if total % 10000 == 0:

                    print(
                        f"Loaded {total:,} relationships..."
                    )

                batch = []

        if batch:

            load_batch(
                conn,
                batch
            )

            total += len(batch)

    elapsed = (
        time.perf_counter()
        - start_time
    )

    print()
    print("===================================")
    print("AGE Loading Completed")
    print("===================================")

    print(
        f"Relationships loaded: {total:,}"
    )

    print(
        f"Load time: {elapsed:.2f} seconds"
    )

    if elapsed > 0:

        throughput = total / elapsed

        print(
            f"Relationship throughput: "
            f"{throughput:.2f} relationships/sec"
        )


def main():

    print("===================================")
    print("Apache AGE Configuration")
    print("===================================")

    print("Host:", DB_HOST)
    print("Port:", DB_PORT)
    print("Database:", DB_NAME)
    print("User:", DB_USER)

    conn = None

    try:

        print()
        print("Connecting to Apache AGE...")

        conn = get_connection()

        print(
            "Successfully connected to PostgreSQL/AGE!"
        )

        setup_age(conn)

        clear_graph(conn)

        load_dataset(conn)

        print()
        print("===================================")
        print("Verifying AGE Dataset")
        print("===================================")

        nodes = count_nodes(conn)

        relationships = count_relationships(conn)

        print("Nodes:", nodes)
        print("Relationships:", relationships)

        if (
            nodes == 49683
            and relationships == 100000
        ):

            print()
            print(
                "SUCCESS: AGE dataset verified!"
            )

        else:

            print()
            print(
                "WARNING: Dataset counts "
                "do not match expected values."
            )

    except Exception as e:

        print()
        print("ERROR:")
        print(e)

        if conn:
            conn.rollback()

    finally:

        if conn:
            conn.close()

        print()
        print(
            "AGE connection closed."
        )


if __name__ == "__main__":
    main()