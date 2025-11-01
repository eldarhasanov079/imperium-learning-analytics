"""
Script to create tables and load data from CSV files into Neon PostgreSQL database.
This script handles the LA Dataset schema with proper foreign key relationships.
"""

import psycopg2
from psycopg2 import sql
import csv
import os
from datetime import datetime
import sys

# Database connection string
DATABASE_URL = "postgresql://neondb_owner:npg_xiLjwcn3k5UJ@ep-wispy-water-ab8uqcbi-pooler.eu-west-2.aws.neon.tech/neondb?sslmode=require"
"""
Fast CSV → Neon Postgres loader for the LA Dataset (COPY-based).
- No tables are dropped or recreated.
- No Neon branches/replicas are created.
- Skips tables that already contain data (so it won't duplicate).
- Use --truncate TABLE_NAME to re-load a specific table.
"""

import os
import sys
import csv
import argparse
from datetime import datetime
import psycopg2
from psycopg2 import sql

# --- CONFIG ---
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://neondb_owner:npg_xiLjwcn3k5UJ@ep-wispy-water-ab8uqcbi-pooler.eu-west-2.aws.neon.tech/neondb?sslmode=require"  # <-- replace or set env var
)

DATA_DIR = "data/Data New"  # folder where your CSVs live

# Table → CSV filename → Column mapping (load order respects FKs)
# Column mapping specifies the order of columns in the CSV that matches the table
# Note: PostgreSQL converts unquoted identifiers to lowercase
TABLES = [
    ("la_dataset_calendar_dim", "la_dataset_calendar_dim.csv",
     ["date", "year", "month", "day", "week_number", "academic_year", "term", "term_code"]),
    ("la_dataset_person_dim", "la_dataset_person_dim.csv",
     ["p_id"]),
    ("la_dataset_module_instance_dim", "la_dataset_module_instance_dim.csv",
     ["module_instance_id", "module_level", "academic_year_start", "term", "department_id"]),
    ("la_dataset_video_dim", "la_dataset_video_dim.csv",
     ["video_id", "video_length_minutes", "module_instance_id"]),
    ("la_dataset_lms_item_dim", "la_dataset_lms_item_dim.csv",
     ["lms_item_id", "module_instance_id", "type_label", "group_label"]),
    ("la_dataset_person_module_instance_fact", "la_dataset_person_module_instance_fact.csv",
     ["pmi_id", "p_id", "module_instance_id", "module_registration_status"]),
    ("la_dataset_person_module_instance_outcome_fact", "la_dataset_person_module_instance_outcome_fact.csv",
     ["outcome_id", "p_id", "module_instance_id", "mark", "grade_mode"]),
    ("la_dataset_video_activity_by_view_fact", "la_dataset_video_activity_by_view_fact.csv",
     ["pvt_id", "p_id", "video_id", "date", "timestamp", "total_minutes_delivered", "viewing_type"]),
    ("la_dataset_lms_item_activity_by_session_fact", "la_dataset_lms_item_activity_by_session_fact.csv",
     ["pit_id", "date", "p_id", "lms_item_id", "timestamp", "login_id", "interaction_count", "total_seconds_before_next_interaction"]),
]

# --- helpers ---

def rowcount(conn, table_name: str) -> int:
    with conn.cursor() as cur:
        cur.execute(sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(table_name)))
        return cur.fetchone()[0]

def csv_linecount(csv_path: str) -> int:
    # counts data rows (excludes header)
    with open(csv_path, "r", encoding="utf-8") as f:
        return max(sum(1 for _ in f) - 1, 0)

def copy_csv(conn, csv_path: str, table_name: str, columns: list):
    size_mb = os.path.getsize(csv_path) / (1024 * 1024)
    total_rows = csv_linecount(csv_path)
    print(f"\nCOPY {os.path.basename(csv_path)} → {table_name}")
    print(f"  File size: {size_mb:.2f} MB  |  ~{total_rows:,} rows")

    start = datetime.now()
    with open(csv_path, "r", encoding="utf-8") as f, conn.cursor() as cur:
        # Build column list for COPY command
        column_list = sql.SQL(", ").join([sql.Identifier(col) for col in columns])
        copy_sql = sql.SQL("COPY {} ({}) FROM STDIN WITH (FORMAT csv, HEADER true)").format(
            sql.Identifier(table_name),
            column_list
        )
        cur.copy_expert(copy_sql, f)
    conn.commit()
    secs = (datetime.now() - start).total_seconds()
    print(f"  ✓ COPY finished in {secs:.2f}s")

def ensure_csv_exists(csv_path: str):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")

# --- main flow ---

def main():
    parser = argparse.ArgumentParser(description="Fast Neon loader for LA Dataset (COPY-based).")
    parser.add_argument(
        "--truncate",
        metavar="TABLE",
        help="Truncate and re-load a specific table (does not affect others).",
    )
    parser.add_argument(
        "--only",
        metavar="TABLE",
        help="Load only this table (skips all others).",
    )
    args = parser.parse_args()

    print("=" * 80)
    print("LA Dataset – Fast COPY Loader (no replicas, no drops)")
    print("=" * 80)
    print(f"Data directory: {DATA_DIR}")
    print(f"Database URL: {DATABASE_URL.split('@')[-1]}")  # hide user/pass

    try:
        conn = psycopg2.connect(DATABASE_URL)
        print("\n✓ Connected to Neon")
    except Exception as e:
        print(f"\n✗ Connection failed: {e}")
        sys.exit(1)

    try:
        for table_name, csv_name, columns in TABLES:
            if args.only and args.only != table_name:
                continue

            csv_path = os.path.join(DATA_DIR, csv_name)
            ensure_csv_exists(csv_path)

            if args.truncate == table_name:
                print(f"\nTruncating {table_name} …")
                with conn.cursor() as cur:
                    cur.execute(sql.SQL("TRUNCATE {} RESTART IDENTITY CASCADE").format(
                        sql.Identifier(table_name)
                    ))
                conn.commit()
                print("  ✓ Truncated")

            # Skip if already has data and we're not truncating/forcing
            existing = rowcount(conn, table_name)
            if existing > 0 and args.truncate != table_name:
                print(f"\nSkipping {table_name}: already has {existing:,} rows.")
                continue

            # COPY in data
            copy_csv(conn, csv_path, table_name, columns)

        # Summary
        print("\n" + "=" * 80)
        print("Summary (row counts)")
        print("=" * 80)
        for table_name, _, _ in TABLES:
            try:
                cnt = rowcount(conn, table_name)
                print(f"  {table_name}: {cnt:,} rows")
            except Exception as e:
                print(f"  {table_name}: error reading count ({e})")

        print("\n✓ Done. No replicas/branches were created.")
    except Exception as e:
        conn.rollback()
        print(f"\n✗ Error: {e}")
        raise
    finally:
        conn.close()
        print("\nConnection closed.")

if __name__ == "__main__":
    main()
