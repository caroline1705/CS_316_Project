"""Build the whole household database in one step. Run: python3 init_db.py"""
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / "curebase.db"

SCRIPTS = [
    "schema.sql",
    "seed_2026.sql",
    "schema_regimen.sql",
    "seed_regimen.sql",
    "schema_indirect.sql",
    "seed_indirect.sql",
    "seed_childcare.sql",
    "seed_hospital.sql",
    "../assistance/schema_assistance.sql",
    "../assistance/generated_assistance_seed.sql",
    "../pricing/schema_pricing.sql",
    "../pricing/schema_drug_assumptions.sql"
]

if __name__ == "__main__":
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")

    for name in SCRIPTS:
        conn.executescript(
            (HERE / name).read_text(encoding="utf-8")
        )
        print("loaded", name)

    conn.commit()
    conn.close()

    print("Database schema ready:", DB.name)
    print("Import hospital pricing data before initializing drug assumptions.")