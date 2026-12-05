import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"

SCRIPTS = [
    "schema_drug_assumptions.sql",
    "seed_drug_assumptions.sql",
    "seed_drug_pricing_selections.sql",
    "seed_drug_pricing_fallbacks.sql"
]

TABLES = [
    "drug_dosing_assumption",
    "drug_separate_dose",
    "alternative_drug_assumption",
    "drug_pricing_selection",
    "drug_administration_override",
    "drug_pricing_fallback",
    "drug_fallback_source"
]

if not DB.is_file():
    raise FileNotFoundError(f"Database not found: {DB}")

scripts = []

for filename in SCRIPTS:
    script = (HERE / filename).read_text(encoding="utf-8")
    scripts.append(script)

conn = sqlite3.connect(DB)

try:
    conn.execute("PRAGMA foreign_keys = ON")

    migration = "BEGIN;\n" + "\n".join(scripts)

    conn.executescript(migration)

    for table in TABLES:
        violations = conn.execute(
            f"PRAGMA foreign_key_check({table})"
        ).fetchall()

        if violations:
            raise ValueError(
                f"Foreign key violations in {table}: {violations}"
            )

    conn.commit()

    print("Drug assumption migration completed successfully.\n")

    for table in TABLES:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table}: {count} rows")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()