import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"
QUERY_FILE = HERE / "check_treatment_codes.sql"

codes = ["77263", "77300", "77301", "77336", "77412", "77427"]

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

query = QUERY_FILE.read_text()

for code in codes:
    rows = conn.execute(query, ("UNC", code)).fetchall()

    print(f"\nCode {code}: {len(rows)} distinct descriptions")

    for row in rows:
        print(dict(row))

conn.close()