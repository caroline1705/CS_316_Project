import math
import sqlite3
from pathlib import Path
from statistics import median
from decimal import Decimal, ROUND_HALF_UP
from pricing.drug_assumption_loader import (
    load_treatment_drug_assumptions,
    load_alternative_drug_assumptions,
    load_selected_drug_records,
    load_drug_pricing_fallbacks,
    load_breast_drug_schedule
)

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"


REGIMEN_QUERY_FILE = HERE / "get_regimen.sql"
REGIMEN_PHASES_QUERY_FILE = HERE / "get_regimen_phases.sql"
DRUG_PRICE_QUERY_FILE = HERE / "get_drug_price.sql"

REPRESENTATIVE_WEIGHT_KG = 70
REPRESENTATIVE_HEIGHT_CM = 170
REPRESENTATIVE_GFR = 75

REPRESENTATIVE_BSA = math.sqrt(
    REPRESENTATIVE_HEIGHT_CM * REPRESENTATIVE_WEIGHT_KG / 3600
)


TREATMENT_DRUG_ASSUMPTIONS = load_treatment_drug_assumptions()

ALTERNATIVE_DRUG_ASSUMPTIONS = load_alternative_drug_assumptions()

BREAST_DRUG_SCHEDULE = load_breast_drug_schedule()

SELECTED_DRUG_RECORDS = load_selected_drug_records()

DRUG_PRICING_FALLBACKS = load_drug_pricing_fallbacks()

DRUG_ASSUMPTIONS = {}

for treatment_id, administrations in BREAST_DRUG_SCHEDULE.items():
    for code, drug in TREATMENT_DRUG_ASSUMPTIONS[treatment_id].items():
        DRUG_ASSUMPTIONS[code] = {
            **drug,
            "visits": administrations
        }


def calculate_treatment_drug_quantity(
    treatment_id,
    code,
    unit_mg,
    administrations,
    billing_code=None
):
    drug = TREATMENT_DRUG_ASSUMPTIONS[treatment_id][code]

    if billing_code is None:
        billing_code = code

    alternative_key = (treatment_id, code, billing_code)

    if alternative_key in ALTERNATIVE_DRUG_ASSUMPTIONS:
        drug = ALTERNATIVE_DRUG_ASSUMPTIONS[alternative_key]

    if not math.isfinite(unit_mg) or unit_mg <= 0:
        raise ValueError("Drug billing unit must be positive")

    if not isinstance(administrations, int) or administrations <= 0:
        raise ValueError("Administration count must be a positive integer")

    if "loading_dose_per_kg" in drug:
        loading_dose = (
            drug["loading_dose_per_kg"]
            * REPRESENTATIVE_WEIGHT_KG
        )

        maintenance_dose = (
            drug["maintenance_dose_per_kg"]
            * REPRESENTATIVE_WEIGHT_KG
        )

        loading_units = math.ceil(
            loading_dose / unit_mg
        )

        maintenance_units = math.ceil(
            maintenance_dose / unit_mg
        )

        return (
            loading_units
            + maintenance_units * (administrations - 1)
        )

    elif "separate_doses_per_m2" in drug:
        units_per_cycle = 0

        for dose_per_m2 in drug["separate_doses_per_m2"]:
            dose = dose_per_m2 * REPRESENTATIVE_BSA
            units_per_cycle += math.ceil(dose / unit_mg)

        return units_per_cycle * administrations

    elif "target_auc" in drug:
        dose = drug["target_auc"] * (
            REPRESENTATIVE_GFR + 25
        )

    elif "dose_per_m2" in drug:
        dose = drug["dose_per_m2"] * REPRESENTATIVE_BSA

    elif "dose_per_kg" in drug:
        dose = drug["dose_per_kg"] * REPRESENTATIVE_WEIGHT_KG

    elif "fixed_dose_mg" in drug:
        dose = drug["fixed_dose_mg"]

    else:
        raise ValueError(
            f"No supported dosage assumption for {treatment_id}: {code}"
        )

    if "maximum_dose_mg" in drug:
        dose = min(dose, drug["maximum_dose_mg"])

    units_per_administration = math.ceil(dose / unit_mg)

    return units_per_administration * administrations


def calculate_drug_quantity(code, unit_mg):
    for treatment_id, administrations in BREAST_DRUG_SCHEDULE.items():
        if code in TREATMENT_DRUG_ASSUMPTIONS[treatment_id]:
            return calculate_treatment_drug_quantity(
                treatment_id,
                code,
                unit_mg,
                administrations
            )

    raise ValueError(f"No breast cancer drug assumption for {code}")


def calculate_drug_packages(code, package_mg):
    return calculate_drug_quantity(code, package_mg)


def get_regimen_drug_requirements(regimen_id):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    try:
        regimen_query = REGIMEN_QUERY_FILE.read_text()

        regimen = conn.execute(
            regimen_query, (regimen_id,)
        ).fetchone()

        if regimen is None:
            raise ValueError(f"Unknown regimen: {regimen_id}")

        phases_query = REGIMEN_PHASES_QUERY_FILE.read_text()

        phases = conn.execute(
            phases_query, (regimen_id,)
        ).fetchall()

        requirements = []

        for phase in phases:
            treatment_id = phase["treatment_id"]

            if treatment_id not in TREATMENT_DRUG_ASSUMPTIONS:
                continue

            administrations = phase["drug_administrations"]

            for code, drug in TREATMENT_DRUG_ASSUMPTIONS[treatment_id].items():
                requirements.append({
                    "phase_no": phase["phase_no"],
                    "treatment_id": treatment_id,
                    "code": code,
                    "drug_name": drug["name"],
                    "administrations": administrations
                })

        return requirements

    finally:
        conn.close()


def calculate_illustrative_drug_costs(
    hospital_id="UNC",
    payer_name="BCBS NC",
    plan_name="Blue Select/HMO/PPO",
    regimen_id="BREAST_ACT_H"
):
    pricing_key = (hospital_id, payer_name, plan_name)

    selected_records = SELECTED_DRUG_RECORDS.get(
        pricing_key, {}
    )

    requirements = get_regimen_drug_requirements(regimen_id)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    results = []
    missing_codes = []
    missing_components = []
    total_cost = 0
    pricing_models = set()

    try:
        drug_price_query = DRUG_PRICE_QUERY_FILE.read_text()
        
        for requirement in requirements:
            treatment_id = requirement["treatment_id"]
            phase_no = requirement["phase_no"]
            code = requirement["code"]
            administrations = requirement["administrations"]

            drug = TREATMENT_DRUG_ASSUMPTIONS[treatment_id][code]

            if code not in selected_records:
                missing_codes.append(code)

                missing_components.append({
                    **requirement,
                    "reason": "No configured pricing record"
                })

                continue

            selected = selected_records[code]

            record_id = selected["record_id"]

            billing_code = selected.get(
                "billing_code", code
            )

            alternative_key = (treatment_id, code, billing_code)

            if alternative_key in ALTERNATIVE_DRUG_ASSUMPTIONS:
                drug = ALTERNATIVE_DRUG_ASSUMPTIONS[alternative_key]


            pricing_model = selected.get(
                "pricing_model", "package"
            )

            if pricing_model == "package":
                unit_mg = selected["package_mg"]

            elif pricing_model == "billing_unit":
                unit_mg = selected["billing_unit_mg"]

            else:
                raise ValueError(
                    f"Unsupported pricing model: {pricing_model}"
                )

            pricing_models.add(pricing_model)

            quantity = calculate_treatment_drug_quantity(
                treatment_id,
                code,
                unit_mg,
                administrations,
                billing_code
            )

            record = conn.execute(drug_price_query, (
                hospital_id,
                record_id,
                payer_name,
                plan_name,
                billing_code
            )).fetchone()


            if record is None:
                missing_codes.append(code)

                missing_components.append({
                    **requirement,
                    "billing_code": billing_code,
                    "record_id": record_id,
                    "reason": "No matching positive negotiated price"
                })

                continue

            unit_price = record["negotiated_dollar"]

            cost = round(quantity * unit_price, 2)

            results.append({
                "phase_no": phase_no,
                "treatment_id": treatment_id,
                "administrations": administrations,
                "code": code,
                "billing_code": billing_code,
                "drug_name": drug["name"],
                "record_id": record_id,
                "description": record["description"],
                "pricing_model": pricing_model,
                "unit_mg": unit_mg,
                "quantity": quantity,
                "package_mg": (
                    unit_mg if pricing_model == "package"
                    else None
                ),
                "packages": (
                    quantity if pricing_model == "package"
                    else None
                ),
                "billing_unit_mg": (
                    unit_mg if pricing_model == "billing_unit"
                    else None
                ),
                "billing_units": (
                    quantity if pricing_model == "billing_unit"
                    else None
                ),
                "unit_price": unit_price,
                "negotiated_percentage": record["negotiated_percentage"],
                "pricing_methodology": record["pricing_methodology"],
                "drug_unit_of_measurement": record["drug_unit_of_measurement"],
                "drug_type_of_measurement": record["drug_type_of_measurement"],
                "additional_notes": record["additional_notes"],
                "count_raw": record["count_raw"],
                "illustrative_cost": cost
            })

            total_cost += cost

    finally:
        conn.close()

    if pricing_models == {"package"}:
        pricing_assumption = (
            "Published negotiated dollar amount treated as "
            "price per selected drug package for illustration; "
            "actual reimbursement units are not verified"
        )

    elif pricing_models == {"billing_unit"}:
        pricing_assumption = (
            "Published negotiated dollar amount treated as "
            "price per standard HCPCS billing unit for illustration; "
            "actual reimbursement units are not verified"
        )

    elif pricing_models:
        pricing_assumption = (
            "Published negotiated dollar amounts interpreted "
            "using selected package or HCPCS billing units; "
            "actual reimbursement units are not verified"
        )

    else:
        pricing_assumption = (
            "No configured drug pricing assumptions available"
        )

    return {
        "hospital_id": hospital_id,
        "regimen_id": regimen_id,
        "payer_name": payer_name,
        "plan_name": plan_name,
        "representative_weight_kg": REPRESENTATIVE_WEIGHT_KG,
        "representative_height_cm": REPRESENTATIVE_HEIGHT_CM,
        "representative_bsa": round(REPRESENTATIVE_BSA, 3),
        "pricing_assumption": pricing_assumption,
        "all_drugs_priced": (
            bool(requirements) and not missing_components
        ),
        "missing_codes": missing_codes,
        "missing_components": missing_components,
        "required_drug_components": len(requirements),
        "priced_drug_components": len(results),
        "partial_illustrative_drug_cost": (
            round(total_cost, 2) if results else None
        ),
        "representative_gfr": REPRESENTATIVE_GFR,
        "drugs": results,
        "total_illustrative_drug_cost": (
            round(total_cost, 2)
            if requirements and not missing_components
            else None
        )
    }



def calculate_drug_pricing_fallback(
    hospital_id,
    payer_name,
    plan_name,
    regimen_id,
    requirement
):
    treatment_id = requirement["treatment_id"]
    code = requirement["code"]
    phase_no = requirement["phase_no"]
    administrations = requirement["administrations"]

    fallback_key = (
        hospital_id,
        payer_name,
        plan_name,
        regimen_id,
        treatment_id,
        code
    )

    fallback = DRUG_PRICING_FALLBACKS.get(fallback_key)

    if fallback is None:
        return None

    billing_unit_mg = fallback["billing_unit_mg"]

    source_records = []
    normalized_prices = []
    used_hospitals = set()

    for pricing_key in SELECTED_DRUG_RECORDS:
        source_hospital, source_payer, source_plan = pricing_key

        if source_hospital == hospital_id:
            continue

        if source_hospital not in fallback["source_hospitals"]:
            continue

        if source_hospital in used_hospitals:
            continue

        source_estimate = calculate_illustrative_drug_costs(
            hospital_id=source_hospital,
            payer_name=source_payer,
            plan_name=source_plan,
            regimen_id=regimen_id
        )

        matching_drugs = [
            drug for drug in source_estimate["drugs"]
            if drug["treatment_id"] == treatment_id
            and drug["phase_no"] == phase_no
            and drug["code"] == code
            and drug["billing_code"] == code
        ]

        if len(matching_drugs) != 1:
            continue

        drug = matching_drugs[0]

        unit_price = drug["unit_price"]
        unit_mg = drug["unit_mg"]

        if not math.isfinite(unit_price) or unit_price <= 0:
            continue

        if not math.isfinite(unit_mg) or unit_mg <= 0:
            continue

        normalized_price = (
            unit_price / unit_mg * billing_unit_mg
        )

        normalized_prices.append(normalized_price)
        used_hospitals.add(source_hospital)

        source_records.append({
            "hospital_id": source_hospital,
            "payer_name": source_payer,
            "plan_name": source_plan,
            "record_id": drug["record_id"],
            "description": drug["description"],
            "billing_code": drug["billing_code"],
            "pricing_model": drug["pricing_model"],
            "pricing_methodology": drug["pricing_methodology"],
            "original_unit_mg": unit_mg,
            "original_unit_price": unit_price,
            "normalized_unit_mg": billing_unit_mg,
            "normalized_unit_price": normalized_price
        })

    if len(source_records) < fallback["minimum_source_hospitals"]:
        return None

    median_unit_price = median(normalized_prices)

    quantity = calculate_treatment_drug_quantity(
        treatment_id,
        code,
        billing_unit_mg,
        administrations
    )

    decimal_prices = [
        Decimal(str(record["original_unit_price"]))
        / Decimal(str(record["original_unit_mg"]))
        * Decimal(str(billing_unit_mg))
        for record in source_records
    ]

    decimal_median = median(decimal_prices)

    median_unit_price = float(decimal_median)

    illustrative_cost = float(
        (Decimal(quantity) * decimal_median).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    )

    return {
        "target_hospital_id": hospital_id,
        "payer_name": payer_name,
        "plan_name": plan_name,
        "regimen_id": regimen_id,
        "phase_no": phase_no,
        "treatment_id": treatment_id,
        "code": code,
        "billing_code": code,
        "drug_name": requirement["drug_name"],
        "administrations": administrations,
        "pricing_basis": fallback["pricing_basis"],
        "pricing_model": "billing_unit",
        "billing_unit_mg": billing_unit_mg,
        "unit_mg": billing_unit_mg,
        "quantity": quantity,
        "billing_units": quantity,
        "unit_price": median_unit_price,
        "minimum_source_unit_price": min(normalized_prices),
        "maximum_source_unit_price": max(normalized_prices),
        "illustrative_cost": illustrative_cost,
        "imputed": True,
        "record_id": None,
        "source_hospitals": [
            record["hospital_id"]
            for record in source_records
        ],
        "source_records": source_records,
        "num_source_hospitals": len(source_records),
        "original_missing_reason": requirement.get("reason"),
        "limitations": fallback["limitations"]
    }


if __name__ == "__main__":
    for hospital_id, payer_name, plan_name in SELECTED_DRUG_RECORDS:
        result = calculate_illustrative_drug_costs(
            hospital_id,
            payer_name,
            plan_name
        )

        print(f"\nHospital: {hospital_id}")
        print(f"Payer: {payer_name}")
        print(f"Plan: {plan_name}")

        for drug in result["drugs"]:
            if drug["pricing_model"] == "package":
                quantity_label = "packages"
            else:
                quantity_label = "billing units"

            print(
                f"{drug['drug_name']} "
                f"({drug['billing_code']}): "
                f"{drug['quantity']} {quantity_label} x "
                f"${drug['unit_price']:,.2f} = "
                f"${drug['illustrative_cost']:,.2f}"
            )

        print(
            f"Total illustrative drug cost: "
            f"{result['total_illustrative_drug_cost']}"
        )

        print(f"Missing codes: {result['missing_codes']}")
        print(f"All drugs priced: {result['all_drugs_priced']}")
        print(f"Pricing assumption: {result['pricing_assumption']}")