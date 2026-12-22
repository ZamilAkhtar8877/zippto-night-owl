import duckdb

conn = duckdb.connect("data/processed/zippto.duckdb")

with open("sql/01_ingestion.sql", "r") as file:
    query = file.read()

conn.execute(query)

tables = conn.execute("SHOW TABLES").fetchall()

for table in tables:
    table_name = table[0]

    result = conn.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()

    print(f"{table_name}: {result[0]} records")

conn.close()
