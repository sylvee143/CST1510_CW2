"""
load_data.py - Week 10: load the CSV data into the database.
Run it with:  python load_data.py
"""

import csv
from pathlib import Path
from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.records import create_records_table, insert_record, clear_records, count_records
from app_model.users import migrate_users_file

BASE = Path(__file__).parent
DATA = BASE / "DATA"
CSV_PATH = DATA / "raw.csv"

def load_records(conn, csv_path=CSV_PATH):
    """Read raw.csv and INSERT every row into records."""
    clear_records(conn)
    with open(csv_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            insert_record(
                conn,
                time=row["time"],
                place=row["place"],
                mag=float(row["mag"]) if row["mag"] else None,
                mag_type=row["mag_type"],
                depth_km=float(row["depth_km"]) if row["depth_km"] else None,
                latitude=None,
                longitude=None,
            )
    print(f"Loaded {count_records(conn)} records from {csv_path.name}")

def main():
    conn = connect_database()
    create_user_table(conn)
    create_records_table(conn)

    if CSV_PATH.exists():
        load_records(conn, CSV_PATH)
    else:
        print(f"Could not find {CSV_PATH} - put raw.csv in the DATA folder")

    users_txt = DATA / "users.txt"
    if users_txt.exists():
        added = migrate_users_file(conn, users_txt)
        print(f"Migrated {added} users from users.txt")

    conn.close()
    print("Done.")

if __name__ == "__main__":
    main()