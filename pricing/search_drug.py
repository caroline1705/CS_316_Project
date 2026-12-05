import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"
QUERY_FILE = HERE / "search_drug.sql"

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

query = QUERY_FILE.read_text(encoding="utf-8")

rows = conn.execute(
    query,
    ("UNC", "%CYCLOPHOSPHAMIDE%")
).fetchall()

print(f"Found {len(rows)} standard cyclophosphamide descriptions")

for row in rows:
    print(dict(row))

conn.close()