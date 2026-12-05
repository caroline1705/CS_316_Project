import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"
QUERY_FILE = HERE / "check_drug_codes.sql"

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

query = QUERY_FILE.read_text()

rows = conn.execute(query, ("UNC", "J9267")).fetchall()

print(f"Found {len(rows)} records for J9267")

for row in rows[:15]:
    print(dict(row))

conn.close()