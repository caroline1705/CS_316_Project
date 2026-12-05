import sqlite3
from pathlib import Path

from pricing.sql_loader import load_queries

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"

QUERIES = load_queries(
    HERE / "drug_assumption_queries.sql"
)


def _connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def load_treatment_drug_assumptions():
    conn = _connect()

    try:
        assumptions = {}

        rows = conn.execute(
            QUERIES["get_drug_dosing_assumptions"]
        ).fetchall()

        for row in rows:
            treatment_id = row["treatment_id"]
            code = row["drug_code"]

            drug = {
                "name": row["drug_name"]
            }

            for column in row.keys():
                if column in (
                    "treatment_id",
                    "drug_code",
                    "drug_name"
                ):
                    continue

                if row[column] is not None:
                    drug[column] = row[column]

            assumptions.setdefault(
                treatment_id, {}
            )[code] = drug

        separate_doses = conn.execute(
            QUERIES["get_separate_doses"]
        ).fetchall()

        for row in separate_doses:
            treatment_id = row["treatment_id"]
            code = row["drug_code"]

            drug = assumptions[treatment_id][code]

            drug.setdefault(
                "separate_doses_per_m2", []
            ).append(row["dose_per_m2"])

        return assumptions

    finally:
        conn.close()


def load_alternative_drug_assumptions():
    conn = _connect()

    try:
        assumptions = {}

        rows = conn.execute(
            QUERIES["get_alternative_drug_assumptions"]
        ).fetchall()

        for row in rows:
            key = (
                row["treatment_id"],
                row["drug_code"],
                row["alternative_code"]
            )

            assumptions[key] = {
                "name": row["drug_name"],
                "dose_per_m2": row["dose_per_m2"]
            }

        return assumptions

    finally:
        conn.close()


def load_selected_drug_records():
    conn = _connect()

    try:
        selected_records = {}

        rows = conn.execute(
            QUERIES["get_selected_drug_records"]
        ).fetchall()

        for row in rows:
            key = (
                row["hospital_id"],
                row["payer_name"],
                row["plan_name"]
            )

            code = row["drug_code"]

            selected = {
                "record_id": row["record_id"],
                "billing_code": row["billing_code"],
                "pricing_model": row["pricing_model"]
            }

            if row["pricing_model"] == "package":
                selected["package_mg"] = row["unit_mg"]

            elif row["pricing_model"] == "billing_unit":
                selected["billing_unit_mg"] = row["unit_mg"]

            selected_records.setdefault(
                key, {}
            )[code] = selected

        return selected_records

    finally:
        conn.close()


def load_drug_pricing_fallbacks():
    conn = _connect()

    try:
        fallbacks = {}
        fallback_keys = {}

        rows = conn.execute(
            QUERIES["get_drug_pricing_fallbacks"]
        ).fetchall()

        for row in rows:
            key = (
                row["hospital_id"],
                row["payer_name"],
                row["plan_name"],
                row["regimen_id"],
                row["treatment_id"],
                row["drug_code"]
            )

            fallback_keys[row["fallback_id"]] = key

            fallbacks[key] = {
                "pricing_basis": row["pricing_basis"],
                "billing_unit_mg": row["billing_unit_mg"],
                "minimum_source_hospitals": (
                    row["minimum_source_hospitals"]
                ),
                "limitations": row["limitations"],
                "source_hospitals": []
            }

        sources = conn.execute(
            QUERIES["get_fallback_sources"]
        ).fetchall()

        for row in sources:
            key = fallback_keys[row["fallback_id"]]

            fallbacks[key]["source_hospitals"].append(
                row["hospital_id"]
            )

        return fallbacks

    finally:
        conn.close()


def load_breast_drug_schedule():
    conn = _connect()

    try:
        rows = conn.execute(
            QUERIES["get_breast_drug_schedule"],
            ("BREAST_ACT_H",)
        ).fetchall()

        schedule = {}

        for row in rows:
            schedule[row["treatment_id"]] = (
                row["administrations"]
            )

        return schedule

    finally:
        conn.close()