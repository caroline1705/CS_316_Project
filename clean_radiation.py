from pathlib import Path
from clean_hospital import clean_file

TARGET_CODES = {
    ("77402", "CPT"),
    ("77407", "CPT")
}

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/processed/radiation_expansion")

HOSPITAL_FILES = {
    "DUKE": "duke_hospital_data.csv",
    "WFB": "wake_hospital_data.csv",
    "LEVINE": "levine_hospital_data.csv",
    "ECU": "ecu_hospital_data.csv"
}

for hospital_id, filename in HOSPITAL_FILES.items():
    input_path = RAW_DIR / filename

    print("\n" + "=" * 80)
    print(f"Hospital: {hospital_id}")
    print(f"Source: {input_path}")
    print("=" * 80, flush=True)

    clean_file(
        input_path,
        OUTPUT_DIR,
        hospital_id,
        TARGET_CODES
    )

print("\nAll radiation delivery extractions completed")