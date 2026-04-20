"""
database.py – SQLite setup for Karnataka Real Estate Analyzer
Tables:
  properties  – imported from CSV dataset
  searches    – user search history
  predictions – stored prediction results
"""

import sqlite3
import csv
import os

# On Vercel the root filesystem is read-only; only /tmp is writable.
# Locally we keep the DB next to the source so it persists across restarts.
_IS_VERCEL   = os.environ.get("VERCEL") == "1" or os.environ.get("VERCEL_ENV") is not None
_BASE_DIR    = os.path.dirname(os.path.abspath(__file__))

DB_PATH      = "/tmp/real_estate.db" if _IS_VERCEL else os.path.join(_BASE_DIR, "real_estate.db")
DATASET_PATH = os.path.join(_BASE_DIR, "dataset", "karnataka_properties.csv")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # ── Properties table ────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS properties (
            id             INTEGER PRIMARY KEY,
            city           TEXT NOT NULL,
            locality       TEXT NOT NULL,
            area_sqft      REAL NOT NULL,
            bedrooms       INTEGER NOT NULL,
            bathrooms      INTEGER NOT NULL,
            property_type  TEXT NOT NULL,
            year_built     INTEGER NOT NULL,
            price_lakhs    REAL NOT NULL
        )
    """)

    # ── Searches table ───────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS searches (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            city          TEXT,
            locality      TEXT,
            area_sqft     REAL,
            bedrooms      INTEGER,
            bathrooms     INTEGER,
            property_type TEXT,
            searched_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ── Predictions table ────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            search_id           INTEGER,
            predicted_price     REAL,
            price_5yr           REAL,
            price_10yr          REAL,
            annual_growth_rate  REAL,
            investment_insight  TEXT,
            predicted_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (search_id) REFERENCES searches(id)
        )
    """)

    conn.commit()

    # ── Populate properties from CSV (once) ──────────────────────────────────
    cur.execute("SELECT COUNT(*) as cnt FROM properties")
    if cur.fetchone()["cnt"] == 0:
        _load_csv(cur)
        conn.commit()
        print("[DB] Properties table populated from CSV.")

    conn.close()


def _load_csv(cur):
    with open(DATASET_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [
            (
                int(row["id"]),
                row["city"],
                row["locality"],
                float(row["area_sqft"]),
                int(row["bedrooms"]),
                int(row["bathrooms"]),
                row["property_type"],
                int(row["year_built"]),
                float(row["price_lakhs"]),
            )
            for row in reader
        ]
    cur.executemany(
        """INSERT OR IGNORE INTO properties
           (id, city, locality, area_sqft, bedrooms, bathrooms,
            property_type, year_built, price_lakhs)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        rows,
    )


def save_search(city, locality, area_sqft, bedrooms, bathrooms, property_type):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO searches (city, locality, area_sqft, bedrooms, bathrooms, property_type)
           VALUES (?,?,?,?,?,?)""",
        (city, locality, area_sqft, bedrooms, bathrooms, property_type),
    )
    search_id = cur.lastrowid
    conn.commit()
    conn.close()
    return search_id


def save_prediction(search_id, predicted_price, price_5yr, price_10yr,
                    annual_growth_rate, investment_insight):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO predictions
           (search_id, predicted_price, price_5yr, price_10yr,
            annual_growth_rate, investment_insight)
           VALUES (?,?,?,?,?,?)""",
        (search_id, predicted_price, price_5yr, price_10yr,
         annual_growth_rate, investment_insight),
    )
    conn.commit()
    conn.close()


def get_recent_searches(limit=10):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.*, p.predicted_price, p.price_5yr, p.price_10yr
        FROM searches s
        LEFT JOIN predictions p ON s.id = p.search_id
        ORDER BY s.searched_at DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_city_stats():
    """Average price per locality grouped by city."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT city, locality,
               ROUND(AVG(price_lakhs), 2) AS avg_price,
               COUNT(*) AS total_properties
        FROM properties
        GROUP BY city, locality
        ORDER BY city, avg_price DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_properties_for_city(city):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM properties WHERE city=?", (city,)
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


if __name__ == "__main__":
    init_db()
    print("[DB] Initialisation complete →", DB_PATH)
