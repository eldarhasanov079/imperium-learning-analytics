import psycopg2

DATABASE_URL = "postgresql://neondb_owner:npg_xiLjwcn3k5UJ@ep-wispy-water-ab8uqcbi-pooler.eu-west-2.aws.neon.tech/neondb?sslmode=require"

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

# Get all tables
cur.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public'
    ORDER BY table_name
""")

tables = cur.fetchall()
print("Tables in database:")
for table in tables:
    print(f"\n=== {table[0]} ===")

    # Get columns for each table
    cur.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position
    """, (table[0],))

    columns = cur.fetchall()
    for col_name, col_type in columns:
        print(f"  {col_name}: {col_type}")

conn.close()
