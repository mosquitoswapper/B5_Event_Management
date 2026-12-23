import mysql.connector
from config import DB_PASSWORD

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": DB_PASSWORD,
    "database": "B5_Event_Management_System",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def query(sql, params=(), one=False):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=()):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    cur.close()
    conn.close()


def next_id(table, id_column, prefix, digits):
    row = query(
        f"SELECT {id_column} AS id FROM {table} "
        f"ORDER BY LENGTH({id_column}) DESC, {id_column} DESC LIMIT 1",
        one=True,
    )
    number = int(row["id"][len(prefix):]) + 1 if row else 1
    return f"{prefix}{number:0{digits}d}"
