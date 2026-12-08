from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "playlog.db"
SCHEMA_FILE = BASE_DIR / "sql" / "01_schema.sql"
SEED_FILE = BASE_DIR / "sql" / "02_seed.sql"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    conn = get_connection()

    schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")
    conn.executescript(schema_sql)
    conn.execute("PRAGMA foreign_keys = ON;")

    row = conn.execute("SELECT COUNT(*) AS total FROM platform").fetchone()
    if row["total"] == 0 and SEED_FILE.exists():
        seed_sql = SEED_FILE.read_text(encoding="utf-8")
        conn.executescript(seed_sql)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    conn = get_connection()
    for tabel in ("platform", "game", "log_bermain"):
        jumlah = conn.execute(f"SELECT COUNT(*) FROM {tabel}").fetchone()[0]
        print(f"Tabel {tabel}: {jumlah} baris")
    conn.close()