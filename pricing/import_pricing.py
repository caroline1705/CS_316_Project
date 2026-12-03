import argparse
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

DB = ROOT / "household" / "curebase.db"

BATCH_SIZE = 5000

PRICE_COLUMNS = [
    "record_id",
    "hospital_id",
    "source_file",
    "source_row",
    "description",
    "billing_class",
    "setting",
    "drug_unit_of_measurement",
    "drug_type_of_measurement",
    "payer_name",
    "plan_name",
    "modifiers",
    "negotiated_algorithm",
    "count_raw",
    "pricing_methodology",
    "additional_notes",
    "gross_charge",
    "discounted_cash",
    "negotiated_dollar",
    "negotiated_percentage",
    "median_amount",
    "percentile_10",
    "percentile_90",
    "minimum_charge",
    "maximum_charge"
]

NUMERIC_COLUMNS = [
    "gross_charge",
    "discounted_cash",
    "negotiated_dollar",
    "negotiated_percentage",
    "median_amount",
    "percentile_10",
    "percentile_90",
    "minimum_charge",
    "maximum_charge"
]


def clean_value(value):
    if value is None or value.strip() == "":
        return None

    return value.strip()


def import_prices(conn, prices_file, hospital_id):
    columns = ", ".join(PRICE_COLUMNS)
    placeholders = ", ".join(["?"] * len(PRICE_COLUMNS))

    sql = f"""
        INSERT INTO hospital_price ({columns})
        VALUES ({placeholders})
        ON CONFLICT(hospital_id, record_id) DO NOTHING
    """

    batch = []
    total = 0
    initial_changes = conn.total_changes

    with prices_file.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        missing = set(PRICE_COLUMNS) - set(reader.fieldnames or [])

        if missing:
            raise ValueError(
                f"Missing price CSV columns: {sorted(missing)}"
            )

        for row in reader:
            if clean_value(row["hospital_id"]) != hospital_id:
                raise ValueError(
                    f"Unexpected hospital ID: {row['hospital_id']}"
                )

            if not clean_value(row["record_id"]):
                raise ValueError("Missing record ID")

            values = []

            for column in PRICE_COLUMNS:
                value = clean_value(row[column])

                if value is not None and column in NUMERIC_COLUMNS:
                    value = float(value)

                values.append(value)

            batch.append(tuple(values))

            if len(batch) >= BATCH_SIZE:
                conn.executemany(sql, batch)
                total += len(batch)
                batch = []

        if batch:
            conn.executemany(sql, batch)
            total += len(batch)

    inserted = conn.total_changes - initial_changes

    print(f"{hospital_id} price records processed: {total:,}")
    print(f"New price records inserted: {inserted:,}")
    print(f"Existing price records skipped: {total - inserted:,}")


def import_codes(conn, codes_file, hospital_id):
    conn.execute("""
        CREATE TEMP TABLE staging_price_codes (
            record_id TEXT NOT NULL,
            code TEXT NOT NULL,
            code_type TEXT NOT NULL,
            code_position INTEGER NOT NULL
        )
    """)

    sql = """
        INSERT INTO staging_price_codes
        (record_id, code, code_type, code_position)
        VALUES (?, ?, ?, ?)
    """

    batch = []
    total = 0

    with codes_file.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required = {
            "record_id",
            "code",
            "code_type",
            "code_position"
        }

        missing = required - set(reader.fieldnames or [])

        if missing:
            raise ValueError(
                f"Missing code CSV columns: {sorted(missing)}"
            )

        for row in reader:
            record_id = clean_value(row["record_id"])
            code = clean_value(row["code"])
            code_type = clean_value(row["code_type"])
            position = clean_value(row["code_position"])

            if not record_id or not code or not code_type or not position:
                raise ValueError(
                    f"Incomplete billing code row: {row}"
                )

            batch.append(
                (record_id, code, code_type, int(position))
            )

            if len(batch) >= BATCH_SIZE:
                conn.executemany(sql, batch)
                total += len(batch)
                batch = []

        if batch:
            conn.executemany(sql, batch)
            total += len(batch)

    conn.execute("""
        CREATE INDEX idx_staging_record_id
        ON staging_price_codes(record_id)
    """)

    unmatched = conn.execute("""
        SELECT COUNT(*)
        FROM staging_price_codes s
        LEFT JOIN hospital_price p
            ON s.record_id = p.record_id
            AND p.hospital_id = ?
        WHERE p.price_id IS NULL
    """, (hospital_id,)).fetchone()[0]

    if unmatched:
        raise ValueError(
            f"{unmatched:,} billing codes have no matching price"
        )

    initial_changes = conn.total_changes

    conn.execute("""
        INSERT INTO hospital_price_code
        (price_id, code, code_type, code_position)
        SELECT p.price_id, s.code, s.code_type, s.code_position
        FROM staging_price_codes s
        JOIN hospital_price p
            ON s.record_id = p.record_id
            AND p.hospital_id = ?
        ON CONFLICT(price_id, code, code_type, code_position)
        DO NOTHING
    """, (hospital_id,))

    inserted = conn.total_changes - initial_changes

    conn.execute("DROP TABLE staging_price_codes")

    print(f"{hospital_id} billing codes processed: {total:,}")
    print(f"New billing code associations inserted: {inserted:,}")
    print(f"Existing billing code associations skipped: {total - inserted:,}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--hospital", required=True)

    parser.add_argument(
        "--input-dir",
        type=Path,
        default=ROOT / "data" / "processed"
    )

    args = parser.parse_args()

    hospital_id = args.hospital.upper()
    prefix = hospital_id.lower()

    prices_file = args.input_dir / f"{prefix}_prices.csv"
    codes_file = args.input_dir / f"{prefix}_price_codes.csv"

    if not DB.is_file():
        raise FileNotFoundError(f"Database not found: {DB}")

    if not prices_file.is_file():
        raise FileNotFoundError(
            f"Prices file not found: {prices_file}"
        )

    if not codes_file.is_file():
        raise FileNotFoundError(
            f"Codes file not found: {codes_file}"
        )

    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        conn.execute("BEGIN")

        existing_columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(hospital_price)"
            )
        }

        missing = set(PRICE_COLUMNS) - existing_columns

        if missing:
            raise ValueError(
                f"Missing hospital_price columns: {sorted(missing)}"
            )

        hospital = conn.execute("""
            SELECT hospital_id
            FROM hospital
            WHERE hospital_id = ?
        """, (hospital_id,)).fetchone()

        if hospital is None:
            raise ValueError(
                f"{hospital_id} is missing from the hospital table"
            )

        existing = conn.execute("""
            SELECT COUNT(*)
            FROM hospital_price
            WHERE hospital_id = ?
        """, (hospital_id,)).fetchone()[0]

        print(f"Hospital: {hospital_id}")
        print(f"Existing pricing records: {existing:,}")
        print(f"Prices file: {prices_file}")
        print(f"Codes file: {codes_file}")

        import_prices(conn, prices_file, hospital_id)
        import_codes(conn, codes_file, hospital_id)

        conn.commit()

        print("Import completed successfully")
        print(f"Database: {DB}")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()