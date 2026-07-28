import sqlite3
import json
from datetime import datetime, timezone

def save_generation(percussion, latent):
    conn = get_connection()
    try:
        fila = conn.execute(
            "SELECT MAX(class_index) FROM generations WHERE percussion = ?",
            (percussion,)
        ).fetchone()
        class_index = (fila[0] or 0) + 1

        cur = conn.execute(
            "INSERT INTO generations (percussion, class_index, latent, created_at) "
            "VALUES (?, ?, ?, ?)",
            (percussion, class_index, json.dumps(latent),
             datetime.now(timezone.utc).isoformat())
        )
        conn.commit()
        return {"id": cur.lastrowid, "name": f"{percussion}_{class_index}"}
    finally:
        conn.close()
        
DB_PATH = "data/generations.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS generations (
            id           INTEGER PRIMARY KEY,
            percussion   TEXT    NOT NULL,
            class_index  INTEGER NOT NULL,
            latent       TEXT    NOT NULL,
            created_at   TEXT    NOT NULL,
            UNIQUE (percussion, class_index)
        )
    """)
    conn.commit()
    conn.close()