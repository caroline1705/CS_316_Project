import math
import sqlite3
from pathlib import Path
from statistics import median
from decimal import Decimal, ROUND_HALF_UP

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "household" / "curebase.db"

REPRESENTATIVE_WEIGHT_KG = 70
REPRESENTATIVE_HEIGHT_CM = 170
REPRESENTATIVE_GFR = 75

REPRESENTATIVE_BSA = math.sqrt(
    REPRESENTATIVE_HEIGHT_CM * REPRESENTATIVE_WEIGHT_KG / 3600
)

TREATMENT_DRUG_ASSUMPTIONS = {
    "AC": {
        "J9000": {
            "name": "Doxorubicin",
            "dose_per_m2": 60
        },
        "J9075": {
            "name": "Cyclophosphamide",
            "dose_per_m2": 600
        }
    },
    "PACLITAXEL": {
        "J9267": {
            "name": "Paclitaxel",
            "dose_per_m2": 175
        }
    },
    "TRASTUZUMAB": {
        "J9355": {
            "name": "Trastuzumab",
            "loading_dose_per_kg": 8,
            "maintenance_dose_per_kg": 6
        }
    }
}


TREATMENT_DRUG_ASSUMPTIONS.update({
    "LUNG_CRT": {
        "J9045": {
            "name": "Carboplatin",
            "target_auc": 2
        },
        "J9267": {
            "name": "Paclitaxel",
            "dose_per_m2": 45
        }
    },
    "DURVALUMAB": {
        "J9173": {
            "name": "Durvalumab",
            "fixed_dose_mg": 1500
        }
    },
    "FOLFOX": {
        "J9263": {
            "name": "Oxaliplatin",
            "dose_per_m2": 85
        },
        "J0640": {
            "name": "Leucovorin",
            "dose_per_m2": 400
        },
        "J9190": {
            "name": "Fluorouracil",
            "separate_doses_per_m2": [400, 2400]
        }
    },
    "ADT": {
        "J9217": {
            "name": "Leuprolide",
            "fixed_dose_mg": 22.5
        }
    },
    "R_CHOP": {
        "J9312": {
            "name": "Rituximab",
            "dose_per_m2": 375
        },
        "J9075": {
            "name": "Cyclophosphamide",
            "dose_per_m2": 750
        },
        "J9000": {
            "name": "Doxorubicin",
            "dose_per_m2": 50
        },
        "J9370": {
            "name": "Vincristine",
            "dose_per_m2": 1.4,
            "maximum_dose_mg": 2
        }
    },
    "RITUXIMAB": {
        "J9312": {
            "name": "Rituximab",
            "dose_per_m2": 375
        }
    }
})

ALTERNATIVE_DRUG_ASSUMPTIONS = {
    ("FOLFOX", "J0640", "J0641"): {
        "name": "Levoleucovorin",
        "dose_per_m2": 200
    }
}


BREAST_DRUG_SCHEDULE = {
    "AC": 4,
    "PACLITAXEL": 4,
    "TRASTUZUMAB": 17
}

DRUG_ASSUMPTIONS = {}

for treatment_id, administrations in BREAST_DRUG_SCHEDULE.items():
    for code, drug in TREATMENT_DRUG_ASSUMPTIONS[treatment_id].items():
        DRUG_ASSUMPTIONS[code] = {
            **drug,
            "visits": administrations
        }

SELECTED_DRUG_RECORDS = {
    ("UNC", "BCBS NC", "Blue Select/HMO/PPO"): {
        "J9000": {
            "record_id": "60266",
            "package_mg": 50
        },
        "J9075": {
            "record_id": "60615",
            "package_mg": 500
        },
        "J9267": {
            "record_id": "60440",
            "package_mg": 300
        },
        "J9355": {
            "record_id": "59731",
            "package_mg": 150
        }
    },
    ("DUKE", "BCBS", "Commercial/HMO/PPO/Select"): {
        "J9000": {
            "record_id": "102bdcd16aab1c6926279e4c2186310689fda47627e5b6aa68c0e212e7a9cc96",
            "package_mg": 50
        },
        "J9075": {
            "record_id": "1706da6df4c76a6b78d98888026895221204d8a804e44e73ca2c5779dd4d6f7f",
            "package_mg": 500
        },
        "J9267": {
            "record_id": "3f04bdd7c72d38acadccecbc0deed47d77e4462f83ec78a21c2bdb5b821a5341",
            "package_mg": 300
        },
        "J9355": {
            "record_id": "43dda269c6753bd62456855df0e376a73ce14b63d95c3532471a496549680823",
            "package_mg": 150
        }
    },
    ("WFB", "Blue Cross Blue Shield", "HMO/PPO"): {
        "J9000": {
            "record_id": "06ea5ce4aee3076312561b056011a2ab97b5a6434a895e784c029fe623074d5d",
            "billing_code": "J9000",
            "pricing_model": "billing_unit",
            "billing_unit_mg": 10
        },
        "J9075": {
            "record_id": "80763a585f50e442e6acff1231cb434f860550523d12d176f0eddeec72d41695",
            "billing_code": "J9076",
            "pricing_model": "billing_unit",
            "billing_unit_mg": 5
        },
        "J9267": {
            "record_id": "d208982116d48faccc018871a7b26d2f69f0fff60205e77611c3a184677290ab",
            "billing_code": "J9267",
            "pricing_model": "billing_unit",
            "billing_unit_mg": 1
        },
        "J9355": {
            "record_id": "eefa7d32597ade4a351c1b3c100d52b4673b38b25f81ba04618f22883d673806",
            "billing_code": "J9355",
            "pricing_model": "billing_unit",
            "billing_unit_mg": 10
        }
    },
    ("LEVINE", "Blue Cross Blue Shield of North Carolina", "HMO-PPO Managed Care"): {
        "J9000": {
            "record_id": "9d49b764b30528ee79e416b5d8e94f6594819466abbdf9ab6ba27950f1ceaf5d",
            "package_mg": 50
        },
        "J9075": {
            "record_id": "1323b2f1c7d59d4cb53105b2dae9e2d718552e2198b5737ad6ef36658d923cd4",
            "package_mg": 500
        },
        "J9267": {
            "record_id": "0d68abe528129639dcfa9ee5d46aaa0a4715d84b6871bed0dfe35f65c0cc66ad",
            "package_mg": 300
        },
        "J9355": {
            "record_id": "7df3ba3d6fce9af83a3dd7eb35339b8dc186122ac5afb87e22f5196f4c4aa413",
            "package_mg": 150
        }
    },
    ("ECU", "BCBS [1013]", "BCBS BLUE OPTIONS HRA/HSA [1023]"): {
        "J9000": {
            "record_id": "2a28f51b2cbdeeff6f0e8585c76eb383bbddbf775b5a96d13b1bfe8b47bc223b",
            "package_mg": 50
        },
        "J9075": {
            "record_id": "470e1b495840c7000e29111647a174df9e30545a5993561ccdb08759d9fb0477",
            "package_mg": 500
        },
        "J9267": {
            "record_id": "ba9b2efeb29a3341ca3a33e7e42541f2bd001b1512d697085e3812812a628723",
            "package_mg": 100.2
        },
        "J9355": {
            "record_id": "13a69e9782bead1a83f1ee0c754c05d1a825d2a9ce379bcf449cc5afb93453e4",
            "package_mg": 150
        }
    }
}


SELECTED_DRUG_RECORDS[
    ("UNC", "BCBS NC", "Blue Select/HMO/PPO")
].update({
    "J9045": {
        "record_id": "62155",
        "package_mg": 600
    },
    "J9173": {
        "record_id": "59736",
        "package_mg": 500
    },
    "J0640": {
        "record_id": "60189",
        "package_mg": 500
    },
    "J9190": {
        "record_id": "63217",
        "package_mg": 500
    },
    "J9217": {
        "record_id": "60504",
        "package_mg": 22.5
    },
    "J9312": {
        "record_id": "60156",
        "package_mg": 500
    },
    "J9370": {
        "record_id": "59315",
        "package_mg": 2
    }
})


SELECTED_DRUG_RECORDS[
    ("DUKE", "BCBS", "Commercial/HMO/PPO/Select")
].update({
    "J9045": {
        "record_id": "091453ea3d3bba20b5adfa05c0b047983b6d5db1ad584972a6af13788f841d7a",
        "package_mg": 600
    },
    "J9173": {
        "record_id": "42be8359fd0a1ddefcd9d63449652c45c1d36e09a3f4a67413e84662340ddcce",
        "package_mg": 500
    },
    "J9263": {
        "record_id": "0a50d1cdbb37baa68b8c578653a8a26e461888f260132a57217fb4b32e9acd87",
        "package_mg": 100
    },
    "J0640": {
        "record_id": "6d65b384fc2b3cd3d3dfb689398ef1a2d5fbe924476b50832c552462a9e82c57",
        "package_mg": 500
    },
    "J9190": {
        "record_id": "1e0c0e69daab8aef8b1da95ae0041efc3e2b90c8a7799888ccdc6578c3dcd702",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 500
    },
    "J9217": {
        "record_id": "313371c3236f1a0ebad48c0f6e4c2478ab8057dad11b0b91b7872ec23deb4222",
        "package_mg": 22.5
    },
    "J9312": {
        "record_id": "a2aad2792ef921e802c29373f8df5d9c6f92f30d92e869d9cd04e42bb5154b94",
        "package_mg": 500
    },
    "J9370": {
        "record_id": "ab4b97f4a253e7e32638992484ddc46b644881df2c9bf2c4ea858094efb79e5d",
        "package_mg": 2
    }
})


SELECTED_DRUG_RECORDS[
    ("WFB", "Blue Cross Blue Shield", "HMO/PPO")
].update({
    "J9045": {
        "record_id": "e559a22c1749cd2d895c10f87d2f6aa4ef145a4ae57d5a6421055426b7173817",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 50
    },
    "J9173": {
        "record_id": "13ca5d7838a5bc9724fb5ccb16bae3a9366903009594c1005c765e70701c1dfc",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 10
    },
    "J9263": {
        "record_id": "c23da6859ba6757b595f3f89c0af0265bb0a3b3b1782ab27ce62d6d4bcf2806b",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 0.5
    },
    "J0640": {
        "record_id": "647135b069f68037ffba73e90dd117d1e2049cbd0909b534f9095bfdb57bc514",
        "billing_code": "J0641",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 0.5
    },
    "J9190": {
        "record_id": "ead6bf94541d1bb3c440f14e714017c367ef8a185538b594f61cc1c528aeab47",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 500
    },
    "J9217": {
        "record_id": "92b83b6246caf01b19a70e8118ce9cf341b0a7622f62f780c0e598072535782d",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 7.5
    },
    "J9312": {
        "record_id": "39e9eb842ecc1006fa467f38380afbd7607f645b46c6e3c620f18e56116fa481",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 10
    },
    "J9370": {
        "record_id": "47708ea4c2c7bac8390e19932aa0d629f3e2e0507632236357dfc83206e129b2",
        "pricing_model": "billing_unit",
        "billing_unit_mg": 1
    }
})


SELECTED_DRUG_RECORDS[
    (
        "LEVINE",
        "Blue Cross Blue Shield of North Carolina",
        "HMO-PPO Managed Care"
    )
].update({
    "J9045": {
        "record_id": "29c82f8816e77827f5e2095df3cdadc789c2d24fd9cd364131d2f7d74933d8de",
        "package_mg": 600
    },
    "J9173": {
        "record_id": "77dbc97cc665fd842a22c0b2b87e4997da010c3807e1d5eda10b735f1ff99e63",
        "package_mg": 500
    },
    "J9263": {
        "record_id": "05df52f7c44c22ecf0915a02bc38bb937ed5db5869d5749179da5b4a11d2b3c7",
        "package_mg": 100
    },
    "J0640": {
        "record_id": "ea46fd06edd4eca4b1701ad6f99f40cb7fed0b7a961e34d93857f35665dc1b98",
        "package_mg": 500
    },
    "J9190": {
        "record_id": "01ea8c473eb3590c3649ed40e8bf88a4ba08515b100c6a28ffb1ead4038f6ec4",
        "package_mg": 500
    },
    "J9217": {
        "record_id": "d00b9a15f5cf5d0bb0be39f1ba9a7c5672062c9ca44582247b32efc20e1c3e43",
        "package_mg": 22.5
    },
    "J9312": {
        "record_id": "2ed1ca9487a7b88f27e9dccb6936a7d01cb7bbce67d3cd907f74d78aede7ce70",
        "package_mg": 500
    },
    "J9370": {
        "record_id": "09fe4f8c0120abe2d04bc8427b98359fd1bc282565a4d508e3fbd02f798026ab",
        "package_mg": 2
    }
})


SELECTED_DRUG_RECORDS[
    ("ECU", "BCBS [1013]", "BCBS BLUE OPTIONS HRA/HSA [1023]")
].update({
    "J9045": {
        "record_id": "f3a5da47380f342d9d5f69396c2b3d35fa8b27aeb39915503c6340cb64c56752",
        "package_mg": 150
    },
    "J9173": {
        "record_id": "ba7bcbcbd774d32f99815de755dc6a7a916b73aea7644cb38ea36f8189b2021c",
        "package_mg": 500
    },
    "J9263": {
        "record_id": "c5b3a22942af8e16f3a6eee4f15c6581acc7ff408d26031fd617bce2c4ae529c",
        "package_mg": 100
    },
    "J0640": {
        "record_id": "07a847251db03258eae99680d634ca7f0c9e393a3d3edce304781a9104d94eee",
        "package_mg": 500
    },
    "J9190": {
        "record_id": "f68555e377ede6c3e59c043eb9257e6f240a39b888b2a89a42df4f958a7dbd99",
        "package_mg": 500
    },
    "J9217": {
        "record_id": "e60ae49785e2ac58825c15682f1e9d4dd60f187381be2374d0ff49b98478b70c",
        "package_mg": 22.5
    },
    "J9312": {
        "record_id": "f2e0944b216544bd69374f41bef134832158f53f783eef680dcc72875d41d462",
        "package_mg": 500
    },
    "J9370": {
        "record_id": "17eea095a7c625fe6b0597e47e5e102aa6760300aace751d70c29e6eada07d6a",
        "package_mg": 2
    }
})


DRUG_PRICING_FALLBACKS = {
    (
        "UNC",
        "BCBS NC",
        "Blue Select/HMO/PPO",
        "CRC_FOLFOX",
        "FOLFOX",
        "J9263"
    ): {
        "pricing_basis": "cross_hospital_median",
        "billing_unit_mg": 0.5,
        "source_hospitals": [
            "DUKE",
            "WFB",
            "LEVINE",
            "ECU"
        ],
        "minimum_source_hospitals": 4,
        "limitations": (
            "UNC publishes oxaliplatin pricing records, but "
            "their reimbursement units cannot be reliably "
            "established. This estimate uses the median "
            "normalized price from four other hospitals. "
            "Source insurance plans and pricing methodologies "
            "differ, and reimbursement units are assumed. "
            "This is not a published UNC negotiated price."
        )
    }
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
        regimen = conn.execute("""
            SELECT regimen_id
            FROM regimen
            WHERE regimen_id = ?
        """, (regimen_id,)).fetchone()

        if regimen is None:
            raise ValueError(f"Unknown regimen: {regimen_id}")

        phases = conn.execute("""
            SELECT
                phase_no,
                treatment_id,
                num_cycles,
                visits_per_cycle
            FROM regimen_phase
            WHERE regimen_id = ?
            ORDER BY phase_no
        """, (regimen_id,)).fetchall()

        requirements = []

        for phase in phases:
            treatment_id = phase["treatment_id"]

            if treatment_id not in TREATMENT_DRUG_ASSUMPTIONS:
                continue

            if treatment_id == "LUNG_CRT":
                administrations = 6
            else:
                administrations = phase["num_cycles"]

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

            record = conn.execute("""
                SELECT DISTINCT
                    p.record_id,
                    p.description,
                    p.negotiated_dollar,
                    p.negotiated_percentage,
                    p.pricing_methodology,
                    p.drug_unit_of_measurement,
                    p.drug_type_of_measurement,
                    p.additional_notes,
                    p.count_raw
                FROM hospital_price p
                JOIN hospital_price_code c
                    ON p.price_id = c.price_id
                WHERE p.hospital_id = ?
                    AND p.record_id = ?
                    AND p.payer_name = ?
                    AND p.plan_name = ?
                    AND LOWER(TRIM(p.setting)) IN ('outpatient', 'both')
                    AND c.code = ?
                    AND c.code_type = 'HCPCS'
                    AND p.negotiated_dollar > 0
                    AND COALESCE(p.modifiers, '') = ''
            """, (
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