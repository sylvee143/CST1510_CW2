"""
records.py - Week 10: everything about the earthquake records.
"""

def create_records_table(conn):
    """Create the records table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time TEXT NOT NULL,
            place TEXT,
            mag REAL,
            mag_type TEXT,
            depth_km REAL,
            latitude REAL,
            longitude REAL
        )
    """)
    conn.commit()

def insert_record(conn, time, place, mag, mag_type, depth_km, latitude, longitude):
    """INSERT one record. Returns the new row id."""
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO records (time, place, mag, mag_type, depth_km, latitude, longitude)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (time, place, mag, mag_type, depth_km, latitude, longitude),
    )
    conn.commit()
    return cur.lastrowid

def count_records(conn):
    """COUNT every record."""
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM records")
    return cur.fetchone()[0]

def get_records(conn, limit=None):
    """SELECT all records (newest first)."""
    cur = conn.cursor()
    if limit is not None:
        cur.execute("SELECT * FROM records ORDER BY time DESC LIMIT ?", (limit,))
    else:
        cur.execute("SELECT * FROM records ORDER BY time DESC")
    return cur.fetchall()

def get_records_above_avg(conn):
    """SELECT only records where mag is above the average mag."""
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM records WHERE mag > (SELECT AVG(mag) FROM records)"
    )
    return cur.fetchall()

def get_record_by_id(conn, record_id):
    """SELECT one record by its id, or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM records WHERE id = ?", (record_id,))
    return cur.fetchone()

def delete_record(conn, record_id):
    """DELETE one record by its id."""
    cur = conn.cursor()
    cur.execute("DELETE FROM records WHERE id = ?", (record_id,))
    conn.commit()
    return cur.rowcount

def clear_records(conn):
    """DELETE every record. Used when we re-load the data."""
    cur = conn.cursor()
    cur.execute("DELETE FROM records")
    conn.commit()