
import argparse
import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import hashlib
import json

PRICE_COLUMNS = {
    "standard_charge|gross": "gross_charge",
    "standard_charge|discounted_cash": "discounted_cash",
    "standard_charge|negotiated_dollar": "negotiated_dollar",
    "standard_charge|negotiated_percentage": "negotiated_percentage",
    "median_amount": "median_amount",
    "10th_percentile": "percentile_10",
    "90th_percentile": "percentile_90",
    "standard_charge|min": "minimum_charge",
    "standard_charge|max": "maximum_charge",
}

TEXT_COLUMNS = {
    "description": "description",
    "billing_class": "billing_class",
    "setting": "setting",
    "drug_unit_of_measurement": "drug_unit_of_measurement",
    "drug_type_of_measurement": "drug_type_of_measurement",
    "modifiers": "modifiers",
    "standard_charge|negotiated_algorithm": "negotiated_algorithm",
    "count": "count_raw",
    "standard_charge|methodology": "pricing_methodology",
    "additional_generic_notes": "additional_notes",
}

PAYER_FIELDS = {
    "negotiated_dollar": "negotiated_dollar",
    "negotiated_percentage": "negotiated_percentage",
    "negotiated_algorithm": "negotiated_algorithm",
    "methodology": "pricing_methodology",
}


BREAST_CODES = {
    ("96413", "CPT"),
    ("J9000", "HCPCS"),
    ("J9075", "HCPCS"),
    ("J9072", "HCPCS"),
    ("J9076", "HCPCS"),
    ("J9267", "HCPCS"),
    ("J9355", "HCPCS"),
    ("77300", "CPT"),
    ("77336", "CPT"),
    ("77412", "CPT")
}


ADDITIONAL_CODES = {
    ("J9045", "HCPCS"),
    ("J9173", "HCPCS"),
    ("J9263", "HCPCS"),
    ("J0640", "HCPCS"),
    ("J9190", "HCPCS"),
    ("J9217", "HCPCS"),
    ("J9312", "HCPCS"),
    ("J9370", "HCPCS"),
    ("96402", "CPT"),
    ("96411", "CPT"),
    ("96415", "CPT"),
    ("96416", "CPT"),
    ("96417", "CPT"),
    ("96521", "CPT"),
    ("96523", "CPT"),
    ("77385", "CPT"),
    ("77386", "CPT"),
    ("J0641", "HCPCS"),
    ("J9218", "HCPCS"),
    ("J9219", "HCPCS"),
    ("J1950", "HCPCS"),
    ("Q5115", "HCPCS"),
    ("Q5119", "HCPCS"),
    ("Q5123", "HCPCS")
}

ALL_CANCER_CODES = BREAST_CODES | ADDITIONAL_CODES | {
    ("77402", "CPT"),
    ("77407", "CPT")
}

def clean_number(value):
    value = (value or "").strip()
    if not value:
        return "", False

    number = value.replace(",", "").replace("$", "")

    if number.endswith("%"):
        number = number[:-1].strip()

    try:
        parsed = Decimal(number)
        if not parsed.is_finite():
            return "", True
        return format(parsed, "f"), False
    except InvalidOperation:
        return "", True


def get_payer_columns(headers):
    payer_columns = {}

    for column in headers:
        parts = column.split("|")

        if column.startswith("standard_charge|") and len(parts) >= 3:
            field = parts[-1]

            if field not in PAYER_FIELDS:
                continue

            field = PAYER_FIELDS[field]

            payer = parts[1]
            plan = "|".join(parts[2:-1])

        elif column.startswith("median_amount|"):
            payer = parts[1]
            plan = "|".join(parts[2:])
            field = "median_amount"

        elif column.startswith("10th_percentile|"):
            payer = parts[1]
            plan = "|".join(parts[2:])
            field = "percentile_10"

        elif column.startswith("90th_percentile|"):
            payer = parts[1]
            plan = "|".join(parts[2:])
            field = "percentile_90"

        elif column.startswith("count|"):
            payer = parts[1]
            plan = "|".join(parts[2:])
            field = "count_raw"

        elif column.startswith("additional_payer_notes|"):
            payer = parts[1]
            plan = "|".join(parts[2:])
            field = "additional_notes"

        else:
            continue

        key = (payer, plan)

        if key not in payer_columns:
            payer_columns[key] = {}

        payer_columns[key][field] = column

    return payer_columns


def generate_record_id(source_file, source_row, payer, plan):
    record_key = json.dumps([
        source_file,
        source_row,
        payer,
        plan
    ])

    return hashlib.sha256(record_key.encode("utf-8")).hexdigest()


def get_pricing_entries(raw, pricing_format, payer_columns):
    entries = []

    if pricing_format == "long":
        payer = (raw.get("payer_name") or "").strip()
        plan = (raw.get("plan_name") or "").strip()

        values = {
            "additional_notes": (
                raw.get("additional_payer_notes") or ""
            ).strip(),
            "count_raw": (
                raw.get("count") or ""
            ).strip()
        }

        entries.append((payer, plan, values))

    else:
        for (payer, plan), columns in payer_columns.items():
            values = {}

            for field, column in columns.items():
                values[field] = (raw.get(column) or "").strip()

            if not any(values.values()):
                continue

            entries.append((payer, plan, values))

    return entries


def clean_file(input_path, output_dir, hospital_id, target_codes=None):
    output_dir.mkdir(parents=True, exist_ok=True)

    prefix = hospital_id.lower()

    prices_path = output_dir / f"{prefix}_prices.csv"
    codes_path = output_dir / f"{prefix}_price_codes.csv"
    invalid_path = output_dir / f"{prefix}_invalid_numbers.csv"

    price_fields = [
        "record_id", "hospital_id", "source_file", "source_row",
        "description", "billing_class", "setting",
        "drug_unit_of_measurement", "drug_type_of_measurement",
        "payer_name", "plan_name", "modifiers",
        "negotiated_algorithm", "count_raw", "pricing_methodology",
        "additional_notes"
    ] + list(PRICE_COLUMNS.values())

    code_fields = ["record_id", "code", "code_type", "code_position"]

    numeric_fields = set(PRICE_COLUMNS.values()) | {"count_raw"}

    record_count = 0
    code_count = 0
    invalid_count = 0
    source_count = 0
    matched_count = 0
    code_types = Counter()

    with input_path.open("r", encoding="utf-8-sig", newline="") as source, \
         prices_path.open("w", encoding="utf-8", newline="") as price_file, \
         codes_path.open("w", encoding="utf-8", newline="") as code_file, \
         invalid_path.open("w", encoding="utf-8", newline="") as invalid_file:


        metadata_reader = csv.reader(source)
        first_row = next(metadata_reader)

        if first_row[0].strip() == "hospital_name":
            next(metadata_reader)
            first_data_row = 4
        else:
            source.seek(0)
            first_data_row = 2

        reader = csv.DictReader(source)

        headers = reader.fieldnames or []

        code_columns = []

        for index in range(1, 10):
            code_column = f"code|{index}"
            type_column = f"code|{index}|type"

            if code_column in headers and type_column in headers:
                code_columns.append((code_column, type_column))

        if "payer_name" in headers and "plan_name" in headers:
            pricing_format = "long"
            payer_columns = {}
        else:
            pricing_format = "wide"
            payer_columns = get_payer_columns(headers)

        if not code_columns:
            raise ValueError("No billing code columns found")

        if pricing_format == "wide" and not payer_columns:
            raise ValueError("No payer pricing columns found")

        print(f"Detected pricing format: {pricing_format}")
        print(f"Found {len(code_columns)} billing code columns")

        if pricing_format == "wide":
            print(f"Found {len(payer_columns)} payer/plan combinations")

        price_writer = csv.DictWriter(price_file, fieldnames=price_fields)
        code_writer = csv.DictWriter(code_file, fieldnames=code_fields)
        invalid_writer = csv.writer(invalid_file)

        price_writer.writeheader()
        code_writer.writeheader()
        invalid_writer.writerow(["source_row", "column", "original_value"])

        for source_row, raw in enumerate(reader, start=first_data_row):
            source_count += 1

            if source_count % 500000 == 0:
                print(f"Processed {source_count:,} source rows", flush=True)

            codes = []

            for position, (code_column, type_column) in enumerate(code_columns, start=1):
                code = (raw.get(code_column) or "").strip()
                code_type = (raw.get(type_column) or "").strip().upper()


                if code and code_type:
                    existing_codes = [(item[0], item[1]) for item in codes]

                    if (code, code_type) not in existing_codes:
                        codes.append((code, code_type, position))

            if target_codes is not None:
                row_codes = {
                    (code, code_type)
                    for code, code_type, position in codes
                }

                if not row_codes.intersection(target_codes):
                    continue

            matched_count += 1


            pricing_entries = get_pricing_entries(
                raw,
                pricing_format,
                payer_columns
            )

            for payer, plan, values in pricing_entries:
                record_count += 1

                record_id = generate_record_id(
                    input_path.name,
                    source_row,
                    payer,
                    plan
                )

                cleaned = {
                    "record_id": record_id,
                    "hospital_id": hospital_id,
                    "source_file": input_path.name,
                    "source_row": source_row,
                    "payer_name": payer,
                    "plan_name": plan,
                }   

                for original, target in TEXT_COLUMNS.items():
                    cleaned[target] = (raw.get(original) or "").strip()

                cleaned["payer_name"] = payer
                cleaned["plan_name"] = plan

                for original, target in PRICE_COLUMNS.items():
                    if target in values:
                        original_value = values[target]
                    else:
                        original_value = raw.get(original) or ""

                    value, invalid = clean_number(original_value)
                    cleaned[target] = value

                    if invalid:
                        invalid_writer.writerow([source_row, target, original_value])
                        invalid_count += 1

                for field in ["negotiated_algorithm", "pricing_methodology"]:
                    if field in values:
                       cleaned[field] = values[field]

                generic_notes = cleaned.get("additional_notes", "")
                payer_notes = values.get("additional_notes", "")

                notes = []

                if generic_notes:
                    notes.append(f"Generic: {generic_notes}")

                if payer_notes:
                    notes.append(f"Payer-specific: {payer_notes}")

                cleaned["additional_notes"] = " | ".join(notes)

                cleaned["count_raw"] = values.get("count_raw", "")

                price_writer.writerow(cleaned)

                for code, code_type, position in codes:
                    code_writer.writerow({
                        "record_id": record_id,
                        "code": code,
                        "code_type": code_type,
                        "code_position": position,
                    })

                    code_types[code_type] += 1
                    code_count += 1


    print(f"Total source rows: {source_count:,}")
    print(f"Matching source rows: {matched_count:,}")
    print(f"Excluded source rows: {source_count - matched_count:,}")

    if source_count:
        print(f"Percentage retained: {matched_count / source_count * 100:.4f}%")

    print(f"Pricing records: {record_count:,}")
    print(f"Billing code associations: {code_count:,}")
    print(f"Invalid numeric values: {invalid_count:,}")
    print(f"Code types: {dict(code_types)}")
    print(f"Saved: {prices_path}")
    print(f"Saved: {codes_path}")
    print(f"Saved: {invalid_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=Path)
    parser.add_argument("--hospital", required=True)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/processed")
    )

    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--breast-only", action="store_true")
    scope.add_argument("--all-cancers", action="store_true")

    args = parser.parse_args()

    if args.breast_only:
        target_codes = BREAST_CODES
    elif args.all_cancers:
        target_codes = ALL_CANCER_CODES
    else:
        target_codes = None

    if target_codes is not None:
        print(f"Target billing codes: {len(target_codes)}")

    clean_file(
        args.input_file,
        args.output_dir,
        args.hospital,
        target_codes
    )