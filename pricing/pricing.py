import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"
QUERY_FILE = HERE / "get_treatment_prices.sql"


def get_treatment_prices(hospital_id, code, code_type=None,
                         payer_name=None, plan_name=None):

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    parameters = {
        "hospital_id": hospital_id,
        "code": code,
        "code_type": code_type or None,
        "payer_name": payer_name or None,
        "plan_name": plan_name or None
    }

    try:
        sql = QUERY_FILE.read_text(encoding="utf-8")
        rows = conn.execute(sql, parameters).fetchall()
        results = [dict(row) for row in rows]
    finally:
        conn.close()

    return results