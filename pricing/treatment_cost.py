import sqlite3
from pathlib import Path
import math
from pricing.drug_cost import (
    calculate_illustrative_drug_costs,
    calculate_drug_pricing_fallback,
    SELECTED_DRUG_RECORDS
)

REPRESENTATIVE_WEIGHT_KG = 70
REPRESENTATIVE_HEIGHT_CM = 170

REPRESENTATIVE_BSA = math.sqrt(
    (REPRESENTATIVE_HEIGHT_CM * REPRESENTATIVE_WEIGHT_KG) / 3600
)

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"


EXCLUDED_PROCEDURE_RECORDS = {
    (
        "ECU",
        "77386",
        "bc62b9ca9166311247df3118e1f40b25e6ad4579c2480f52f413892602366039"
    ): (
        "Published gross charge of $0.03 and negotiated price "
        "of $0.01 with zero historical final payments; "
        "requires pricing verification"
    )
}


SELECTED_PROCEDURE_RECORDS = {
    ("DUKE", "BCBS", "Commercial/HMO/PPO/Select"): {
        ("PROSTATE_RT", "77386"): {
            "billing_code": "77407",
            "record_id": "a8c1a96b0c95fe7faf3f449d79e129498d775516161cc7e464c98a906524cd52",
            "source_date": "2026-04-01",
            "reason": "Revised 2026 Level 2 radiation delivery",
            "limitations": (
                "Assumed single-isocenter photon treatment. "
                "No historical claims available. Published negotiated "
                "dollar amount differs from the percentage-based calculation."
            )
        }
    },
    ("WFB", "Blue Cross Blue Shield", "HMO/PPO"): {
        ("PROSTATE_RT", "77386"): {
            "billing_code": "77407",
            "record_id": "d7543b91ae9257cd9dd4a13057f08272e507328fda5ad50afa7fbb8edc15559a",
            "source_date": "2026-11-02",
            "reason": "Revised 2026 Level 2 radiation delivery",
            "limitations": (
                "Assumed single-isocenter photon treatment. "
                "Published record reports 176 historical instances."
            )
        }
    },
    (
        "LEVINE",
        "Blue Cross Blue Shield of North Carolina",
        "HMO-PPO Managed Care"
    ): {
        ("PROSTATE_RT", "77386"): {
            "billing_code": "77407",
            "record_id": "cbf8ce2c8b74ff91a45b51bee485f26b2e73c1f70ed35472697082014a5201f4",
            "source_date": "2026-10-29",
            "reason": "Revised 2026 Level 2 radiation delivery",
            "limitations": (
                "Assumed single-isocenter photon treatment. "
                "Carolinas Medical Center reference pricing. "
                "Levine-specific applicability is unverified. "
                "No services performed during the historical lookback period."
            )
        }
    },
    ("ECU", "BCBS [1013]", "BCBS BLUE OPTIONS HRA/HSA [1023]"): {
        ("PROSTATE_RT", "77386"): {
            "billing_code": "77407",
            "record_id": "13aec64fb1fbdf41d562038e466381b61777ebb46e537bf0b7d13d790483ae84",
            "source_date": "2026-04-01",
            "reason": "Revised 2026 Level 2 radiation delivery",
            "limitations": (
                "Assumed single-isocenter photon treatment. "
                "Zero historical final payments. "
                "Campus applicability and billing classification "
                "are unverified."
            )
        }
    }
}


def get_treatment_cost_components(
    treatment_id,
    hospital_id,
    payer_name,
    plan_name
):
    pricing_key = (hospital_id, payer_name, plan_name)

    selected_drugs = SELECTED_DRUG_RECORDS.get(
        pricing_key, {}
    )

    selected_procedures = SELECTED_PROCEDURE_RECORDS.get(
        pricing_key, {}
    )

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    try:
        conn.execute("""
            CREATE TEMP TABLE billing_code_overrides (
                internal_code TEXT NOT NULL,
                code_type TEXT NOT NULL,
                billing_code TEXT NOT NULL,
                record_id TEXT,
                PRIMARY KEY (internal_code, code_type)
            )
        """)

        overrides = []

        for code, selected in selected_drugs.items():
            billing_code = selected.get("billing_code", code)

            if billing_code != code:
                overrides.append((
                    code,
                    "HCPCS",
                    billing_code,
                    None
                ))

        for procedure_key, selected in selected_procedures.items():
            selected_treatment, code = procedure_key

            if selected_treatment != treatment_id:
                continue

            overrides.append((
                code,
                "CPT",
                selected["billing_code"],
                selected["record_id"]
            ))

        conn.executemany("""
            INSERT INTO billing_code_overrides (
                internal_code,
                code_type,
                billing_code,
                record_id
            )
            VALUES (?, ?, ?, ?)
        """, overrides)

        query = """
            SELECT DISTINCT
                bc.treatment_id,
                bc.component_name,
                bc.code,
                pc.code AS billing_code,
                bc.code_type,
                bc.units_per_cycle,
                bc.billing_frequency,
                p.record_id,
                p.description,
                p.setting,
                p.gross_charge,
                p.discounted_cash,
                p.negotiated_dollar,
                p.negotiated_percentage,
                p.pricing_methodology,
                p.drug_unit_of_measurement,
                p.drug_type_of_measurement,
                p.count_raw
            FROM treatment_billing_code bc
            LEFT JOIN billing_code_overrides o
                ON bc.code = o.internal_code
                AND bc.code_type = o.code_type
                AND (
                    (
                        bc.code_type = 'HCPCS'
                        AND bc.billing_frequency = 'dose_dependent'
                    )
                    OR bc.code_type = 'CPT'
                )
            JOIN hospital_price_code pc
                ON pc.code = COALESCE(o.billing_code, bc.code)
                AND bc.code_type = pc.code_type
            JOIN hospital_price p
                ON pc.price_id = p.price_id
                AND (
                    o.record_id IS NULL
                    OR p.record_id = o.record_id
                )
            WHERE bc.treatment_id = ?
                AND p.hospital_id = ?
                AND p.payer_name = ?
                AND p.plan_name = ?
                AND LOWER(TRIM(p.setting)) IN ('outpatient', 'both')
                AND LOWER(TRIM(COALESCE(p.billing_class, '')))
                    IN ('facility', '')
                AND UPPER(COALESCE(p.description, '')) NOT LIKE '%STUDY%'
                AND (
                    o.record_id IS NULL
                    OR (
                        TRIM(COALESCE(p.modifiers, '')) = ''
                        AND p.negotiated_dollar > 0
                    )
                )
            ORDER BY bc.code, p.record_id
        """

        rows = conn.execute(
            query,
            (treatment_id, hospital_id, payer_name, plan_name)
        ).fetchall()

        results = [dict(row) for row in rows]

        outpatient_codes = set()

        for row in results:
            if (
                row["setting"].strip().lower() == "outpatient"
                and row["negotiated_dollar"] is not None
                and row["negotiated_dollar"] > 0
            ):
                outpatient_codes.add(
                    (row["code"], row["code_type"])
                )

        filtered_results = []

        for row in results:
            code_key = (row["code"], row["code_type"])
            setting = row["setting"].strip().lower()

            if setting == "both" and code_key in outpatient_codes:
                continue

            filtered_results.append(row)

        results = filtered_results

    finally:
        conn.close()

    return results


def summarize_treatment_prices(prices):
    components = {}

    for price in prices:
        code = price["code"]
        amount = price["negotiated_dollar"]

        if amount is None or amount <= 0:
            continue

        if code not in components:
            components[code] = {
                "component_name": price["component_name"],
                "code_type": price["code_type"],
                "prices": []
            }

        components[code]["prices"].append(amount)

    summary = {}
    minimum_sum = 0
    maximum_sum = 0

    for code, component in components.items():
        minimum_price = min(component["prices"])
        maximum_price = max(component["prices"])

        summary[code] = {
            "component_name": component["component_name"],
            "code_type": component["code_type"],
            "minimum_price": minimum_price,
            "maximum_price": maximum_price,
            "num_records": len(component["prices"])
        }

        minimum_sum += minimum_price
        maximum_sum += maximum_price

    return {
        "components": summary,
        "unadjusted_minimum_sum": round(minimum_sum, 2),
        "unadjusted_maximum_sum": round(maximum_sum, 2)
    }



def get_regimen_treatments(regimen_id):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    query = """
        SELECT
            r.regimen_id,
            r.name AS regimen_name,
            rp.phase_no,
            rp.treatment_id,
            t.name AS treatment_name,
            t.modality,
            rp.start_week,
            rp.cycle_length_days,
            rp.num_cycles,
            rp.visits_per_cycle
        FROM regimen r
        JOIN regimen_phase rp
            ON r.regimen_id = rp.regimen_id
        JOIN treatment t
            ON rp.treatment_id = t.treatment_id
        WHERE r.regimen_id = ?
        ORDER BY rp.phase_no
    """

    rows = conn.execute(query, (regimen_id,)).fetchall()
    results = [dict(row) for row in rows]

    conn.close()

    return results




def get_regimen_cost_components(regimen_id, hospital_id, payer_name, plan_name):
    treatments = get_regimen_treatments(regimen_id)

    results = []

    for treatment in treatments:
        treatment_id = treatment["treatment_id"]

        prices = get_treatment_cost_components(
            treatment_id,
            hospital_id,
            payer_name,
            plan_name
        )

        summary = summarize_treatment_prices(prices)

        conn = sqlite3.connect(DB)

        mapping_count = conn.execute("""
            SELECT COUNT(*)
            FROM treatment_billing_code
            WHERE treatment_id = ?
        """, (treatment_id,)).fetchone()[0]

        conn.close()


        priced_codes = set()

        for price in prices:
            amount = price["negotiated_dollar"]

            if amount is not None and amount > 0:
                priced_codes.add(
                    (price["code"], price["code_type"])
                )

        priced_count = len(priced_codes)

        if mapping_count == 0:
            status = "missing_mapping"
        elif priced_count == 0:
            status = "missing_prices"
        elif priced_count < mapping_count:
            status = "partial_pricing"
        else:
            status = "mapped_prices_available"


        results.append({
            "mapped_codes": mapping_count,
            "priced_codes": priced_count,
            "phase_no": treatment["phase_no"],
            "treatment_id": treatment_id,
            "treatment_name": treatment["treatment_name"],
            "num_cycles": treatment["num_cycles"],
            "visits_per_cycle": treatment["visits_per_cycle"],
            "total_visits": treatment["num_cycles"] * treatment["visits_per_cycle"],
            "status": status,
            "pricing_summary": summary
        })

    return results



def get_component_requirements(regimen_id, hospital_id, payer_name, plan_name):
    treatments = get_regimen_treatments(regimen_id)

    results = []

    for treatment in treatments:
        treatment_id = treatment["treatment_id"]

        prices = get_treatment_cost_components(
            treatment_id,
            hospital_id,
            payer_name,
            plan_name
        )

        components = {}

        for price in prices:
            code = price["code"]

            if code not in components:
                components[code] = {
                    "component_name": price["component_name"],
                    "billing_frequency": price["billing_frequency"],
                    "num_price_records": 0
                }

            components[code]["num_price_records"] += 1

        for code, component in components.items():
            frequency = component["billing_frequency"]

            if frequency == "dose_dependent":
                requirement = "Drug dose and billing units"
            elif frequency == "per_encounter":
                requirement = "Number of billable infusion encounters"
            elif frequency == "per_calculation":
                requirement = "Number of dosimetry calculations"
            elif frequency == "periodic":
                requirement = "Number of billable consultations"
            elif frequency == "per_fraction":
                requirement = "Applicable delivery code and number of fractions"
            else:
                requirement = "Billing frequency not specified"

            results.append({
                "phase_no": treatment["phase_no"],
                "treatment_id": treatment_id,
                "code": code,
                "component_name": component["component_name"],
                "billing_frequency": frequency,
                "num_price_records": component["num_price_records"],
                "requirement": requirement
            })

    return results


def get_regimen_quantity_status(regimen_id, hospital_id, payer_name, plan_name):
    treatments = get_regimen_treatments(regimen_id)

    results = []

    for treatment in treatments:
        prices = get_treatment_cost_components(
            treatment["treatment_id"],
            hospital_id,
            payer_name,
            plan_name
        )

        components = {}

        for price in prices:
            code = price["code"]

            if code not in components:
                components[code] = {
                    "component_name": price["component_name"],
                    "billing_frequency": price["billing_frequency"],
                    "units_per_cycle": price["units_per_cycle"],
                    "price_records": []
                }

            components[code]["price_records"].append(price)

        for code, component in components.items():
            units = component["units_per_cycle"]

            if units is None:
                status = "quantity_required"
            elif units <= 0:
                status = "invalid_quantity"
            else:
                status = "quantity_provided"

            results.append({
                "phase_no": treatment["phase_no"],
                "treatment_id": treatment["treatment_id"],
                "code": code,
                "component_name": component["component_name"],
                "billing_frequency": component["billing_frequency"],
                "units_per_cycle": units,
                "quantity_status": status,
                "num_price_records": len(component["price_records"])
            })

    return results


def get_component_quantity(treatment, billing_frequency):
    scheduled_visits = (
        treatment["num_cycles"] * treatment["visits_per_cycle"]
    )

    if billing_frequency == "per_encounter":
        return scheduled_visits, "scheduled_visits"

    elif billing_frequency == "per_fraction":
        return scheduled_visits, "scheduled_fractions"

    elif billing_frequency == "per_cycle":
        return treatment["num_cycles"], "scheduled_cycles"

    elif billing_frequency == "per_chemo_encounter":
        if treatment["treatment_id"] == "LUNG_CRT":
            return 6, "assumed_weekly_chemotherapy"

    elif billing_frequency == "periodic":
        if treatment["treatment_id"] in (
            "BREAST_RT",
            "LUNG_CRT",
            "PROSTATE_RT"
        ):
            if scheduled_visits > 0 and scheduled_visits % 5 == 0:
                return (
                    scheduled_visits // 5,
                    "assumed_physics_consultation_per_five_fractions"
                )
            
    elif billing_frequency == "per_calculation":
        if treatment["treatment_id"] in (
            "BREAST_RT",
            "LUNG_CRT",
            "PROSTATE_RT"
        ):
            return 2, "assumed_two_dosimetry_calculations_per_plan"
        
    return None, "requires_verification"


def get_regimen_quantity_suggestions(regimen_id, hospital_id, payer_name, plan_name):
    treatments = get_regimen_treatments(regimen_id)

    results = []

    for treatment in treatments:
        prices = get_treatment_cost_components(
            treatment["treatment_id"],
            hospital_id,
            payer_name,
            plan_name
        )

        components = {}

        for price in prices:
            key = (price["code"], price["code_type"])

            if key not in components:
                components[key] = price

        for key, component in components.items():
            frequency = component["billing_frequency"]

            suggested_quantity, quantity_source = get_component_quantity(
                treatment,
                frequency
            )

            results.append({
                "phase_no": treatment["phase_no"],
                "treatment_id": treatment["treatment_id"],
                "code": component["code"],
                "code_type": component["code_type"],
                "billing_frequency": frequency,
                "suggested_quantity": suggested_quantity,
                "quantity_source": quantity_source
            })

    return results


def get_treatment_billing_mappings(treatment_id):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT
                treatment_id,
                code,
                code_type,
                component_name,
                units_per_cycle,
                billing_frequency
            FROM treatment_billing_code
            WHERE treatment_id = ?
            ORDER BY code, code_type
        """, (treatment_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_preliminary_regimen_estimate(regimen_id, hospital_id, payer_name, plan_name):
    treatments = get_regimen_treatments(regimen_id)

    pricing_key = (hospital_id, payer_name, plan_name)

    selected_records = SELECTED_DRUG_RECORDS.get(
        pricing_key, {}
    )

    selected_procedures = SELECTED_PROCEDURE_RECORDS.get(
        pricing_key, {}
    )

    results = []

    for treatment in treatments:
        treatment_id = treatment["treatment_id"]

        mappings = get_treatment_billing_mappings(treatment_id)

        prices = get_treatment_cost_components(
            treatment_id,
            hospital_id,
            payer_name,
            plan_name
        )

        components = {}

        scheduled_visits = (
            treatment["num_cycles"] * treatment["visits_per_cycle"]
        )

        for mapping in mappings:
            code = mapping["code"]
            code_type = mapping["code_type"]
            frequency = mapping["billing_frequency"]

            key = (code, code_type)

            billing_code = code
            procedure_override = None
            pricing_basis = "published_billing_code"
            pricing_limitations = None

            if code_type == "HCPCS" and frequency == "dose_dependent":
                selected = selected_records.get(code, {})
                billing_code = selected.get("billing_code", code)

            elif code_type == "CPT":
                procedure_override = selected_procedures.get(
                    (treatment_id, code)
                )

                if procedure_override is not None:
                    billing_code = procedure_override["billing_code"]
                    pricing_basis = "alternative_procedure_scenario"
                    pricing_limitations = procedure_override["limitations"]

                elif (
                    hospital_id == "UNC"
                    and treatment_id == "PROSTATE_RT"
                    and code == "77386"
                ):
                    pricing_basis = "legacy_procedure_proxy"
                    pricing_limitations = (
                        "Legacy IMRT pricing retained because the source "
                        "publication date is unverified. Not directly "
                        "equivalent to revised 2026 Level 2 radiation delivery."
                    )

            suggested_quantity, quantity_source = get_component_quantity(
                treatment,
                frequency
            )

            components[key] = {
                "code": code,
                "billing_code": billing_code,
                "code_type": code_type,
                "component_name": mapping["component_name"],
                "billing_frequency": frequency,
                "suggested_quantity": suggested_quantity,
                "quantity_source": quantity_source,
                "pricing_basis": pricing_basis,
                "pricing_limitations": pricing_limitations,
                "procedure_override": procedure_override,
                "price_records": []
            }

        for price in prices:
            key = (price["code"], price["code_type"])

            exclusion_key = (
                hospital_id,
                price["billing_code"],
                price["record_id"]
            )

            exclusion_reason = EXCLUDED_PROCEDURE_RECORDS.get(
                exclusion_key
            )

            components[key]["price_records"].append({
                "record_id": price["record_id"],
                "billing_code": price["billing_code"],
                "description": price["description"],
                "setting": price["setting"],
                "negotiated_dollar": price["negotiated_dollar"],
                "negotiated_percentage": price["negotiated_percentage"],
                "gross_charge": price["gross_charge"],
                "discounted_cash": price["discounted_cash"],
                "pricing_methodology": price["pricing_methodology"],
                "count_raw": price["count_raw"],
                "excluded": exclusion_reason is not None,
                "exclusion_reason": exclusion_reason
            })

        component_results = []

        for component in components.values():
            amounts = []
            excluded_records = []

            for record in component["price_records"]:
                if record["excluded"]:
                    excluded_records.append(record)
                    continue

                amount = record["negotiated_dollar"]

                if amount is not None and amount > 0:
                    amounts.append(amount)

            component["minimum_price"] = min(amounts) if amounts else None
            component["maximum_price"] = max(amounts) if amounts else None
            component["num_records"] = len(component["price_records"])
            component["num_priced_records"] = len(amounts)
            component["num_excluded_records"] = len(excluded_records)

            if amounts:
                component["pricing_status"] = "prices_available"

            elif excluded_records:
                component["pricing_status"] = "requires_price_verification"

            elif not component["price_records"]:
                component["pricing_status"] = "missing_prices"

            else:
                component["pricing_status"] = "no_positive_negotiated_price"

            component_results.append(component)

        results.append({
            "phase_no": treatment["phase_no"],
            "treatment_id": treatment_id,
            "treatment_name": treatment["treatment_name"],
            "scheduled_visits": scheduled_visits,
            "num_mapped_components": len(mappings),
            "components": component_results
        })

    return results



def calculate_preliminary_regimen_cost(regimen_id, hospital_id, payer_name, plan_name):
    phases = get_preliminary_regimen_estimate(
        regimen_id,
        hospital_id,
        payer_name,
        plan_name
    )

    if not phases:
        raise ValueError(f"No treatment phases found for {regimen_id}")

    drug_costs = calculate_illustrative_drug_costs(
        hospital_id,
        payer_name,
        plan_name,
        regimen_id
    )

    imputed_drug_components = []
    unresolved_drug_components = []

    for requirement in drug_costs["missing_components"]:
        fallback = calculate_drug_pricing_fallback(
            hospital_id,
            payer_name,
            plan_name,
            regimen_id,
            requirement
        )

        if fallback is None:
            unresolved_drug_components.append(requirement)
        else:
            imputed_drug_components.append(fallback)

    imputed_drug_cost = round(
        sum(
            component["illustrative_cost"]
            for component in imputed_drug_components
        ),
        2
    )

    accounted_drug_components = (
        drug_costs["priced_drug_components"]
        + len(imputed_drug_components)
    )

    all_drugs_accounted_for = (
        drug_costs["required_drug_components"] > 0
        and accounted_drug_components
        == drug_costs["required_drug_components"]
        and not unresolved_drug_components
    )

    results = []
    missing_procedure_components = []
    conditional_procedure_components = []

    partial_minimum = 0
    partial_maximum = 0

    required_procedure_components = 0
    priced_procedure_components = 0

    for phase in phases:
        phase_components = []

        for component in phase["components"]:
            quantity = component["suggested_quantity"]
            minimum_price = component["minimum_price"]
            maximum_price = component["maximum_price"]
            frequency = component["billing_frequency"]

            minimum_cost = None
            maximum_cost = None

            if frequency == "dose_dependent":
                cost_status = "handled_by_drug_calculator"

            elif frequency == "conditional":
                cost_status = "conditional_not_included"

                conditional_reason = (
                    "Standalone port maintenance is not assumed to be "
                    "separately billable during routine FOLFOX treatment. "
                    "Additional charges may apply depending on the "
                    "services performed and payer billing rules."
                )

                component["conditional_reason"] = conditional_reason

                conditional_procedure_components.append({
                    "phase_no": phase["phase_no"],
                    "treatment_id": phase["treatment_id"],
                    "code": component["code"],
                    "billing_code": component["billing_code"],
                    "component_name": component["component_name"],
                    "billing_frequency": frequency,
                    "cost_status": cost_status,
                    "conditional_reason": conditional_reason
                })

            else:
                required_procedure_components += 1

                if component["pricing_status"] != "prices_available":
                    cost_status = component["pricing_status"]

                elif quantity is None:
                    cost_status = "unresolved_quantity"

                elif minimum_price is None or maximum_price is None:
                    cost_status = "missing_prices"

                else:
                    minimum_cost = round(
                        quantity * minimum_price, 2
                    )

                    maximum_cost = round(
                        quantity * maximum_price, 2
                    )

                    partial_minimum += minimum_cost
                    partial_maximum += maximum_cost

                    priced_procedure_components += 1

                    cost_status = "included"

                if cost_status != "included":
                    missing_procedure_components.append({
                        "phase_no": phase["phase_no"],
                        "treatment_id": phase["treatment_id"],
                        "code": component["code"],
                        "billing_code": component["billing_code"],
                        "component_name": component["component_name"],
                        "billing_frequency": frequency,
                        "suggested_quantity": quantity,
                        "pricing_status": component["pricing_status"],
                        "cost_status": cost_status
                    })

            phase_components.append({
                **component,
                "minimum_cost": minimum_cost,
                "maximum_cost": maximum_cost,
                "cost_status": cost_status
            })

        results.append({
            **phase,
            "components": phase_components
        })

        partial_minimum = round(partial_minimum, 2)
        partial_maximum = round(partial_maximum, 2)

        drug_subtotal = drug_costs["partial_illustrative_drug_cost"]

        combined_minimum = None
        combined_maximum = None

        if priced_procedure_components > 0 or drug_subtotal is not None:
            available_drug_cost = (
                drug_subtotal if drug_subtotal is not None else 0
            )

            combined_minimum = round(
                partial_minimum + available_drug_cost, 2
            )

            combined_maximum = round(
                partial_maximum + available_drug_cost, 2
            )

        supplemented_drug_subtotal = None
        supplemented_combined_minimum = None
        supplemented_combined_maximum = None

        if drug_subtotal is not None or imputed_drug_components:
            supplemented_drug_subtotal = round(
                (drug_subtotal if drug_subtotal is not None else 0)
                + imputed_drug_cost,
                2
            )

        if combined_minimum is not None or imputed_drug_components:
            supplemented_combined_minimum = round(
                (combined_minimum if combined_minimum is not None else 0)
                + imputed_drug_cost,
                2
            )

        if combined_maximum is not None or imputed_drug_components:
            supplemented_combined_maximum = round(
                (combined_maximum if combined_maximum is not None else 0)
                + imputed_drug_cost,
                2
            )

        all_required_components_accounted_for = (
            required_procedure_components == priced_procedure_components
            and not missing_procedure_components
            and all_drugs_accounted_for
        )

    return {
        "regimen_id": regimen_id,
        "hospital_id": hospital_id,
        "payer_name": payer_name,
        "plan_name": plan_name,
        "estimate_status": "illustrative_partial",
        "complete": False,
        "partial_minimum": partial_minimum,
        "partial_maximum": partial_maximum,
        "required_procedure_components": required_procedure_components,
        "priced_procedure_components": priced_procedure_components,
        "missing_procedure_components": missing_procedure_components,
        "conditional_procedure_components": conditional_procedure_components,
        "num_conditional_procedure_components": len(
            conditional_procedure_components
        ),
        "all_procedures_priced": (
            required_procedure_components > 0
            and required_procedure_components == priced_procedure_components
        ),
        "drug_costs": drug_costs,
        "combined_minimum": combined_minimum,
        "combined_maximum": combined_maximum,
        "contains_imputed_pricing": bool(imputed_drug_components),
        "imputed_drug_components": imputed_drug_components,
        "num_imputed_drug_components": len(imputed_drug_components),
        "imputed_drug_cost": imputed_drug_cost,
        "unresolved_drug_components": unresolved_drug_components,
        "accounted_drug_components": accounted_drug_components,
        "all_drugs_accounted_for": all_drugs_accounted_for,
        "supplemented_drug_subtotal": supplemented_drug_subtotal,
        "supplemented_combined_minimum": supplemented_combined_minimum,
        "supplemented_combined_maximum": supplemented_combined_maximum,
        "all_required_components_accounted_for": (
            all_required_components_accounted_for
        ),
        "total_cost": None,
        "phases": results
    }