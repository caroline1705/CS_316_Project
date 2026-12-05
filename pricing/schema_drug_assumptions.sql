CREATE TABLE IF NOT EXISTS drug_dosing_assumption (
    treatment_id VARCHAR(32) NOT NULL,
    drug_code VARCHAR(32) NOT NULL,
    drug_name TEXT NOT NULL,
    dose_per_m2 REAL,
    dose_per_kg REAL,
    fixed_dose_mg REAL,
    loading_dose_per_kg REAL,
    maintenance_dose_per_kg REAL,
    target_auc REAL,
    maximum_dose_mg REAL,
    PRIMARY KEY (treatment_id, drug_code),
    FOREIGN KEY (treatment_id)
        REFERENCES treatment(treatment_id)
);

CREATE TABLE IF NOT EXISTS drug_separate_dose (
    treatment_id VARCHAR(32) NOT NULL,
    drug_code VARCHAR(32) NOT NULL,
    dose_no INTEGER NOT NULL CHECK (dose_no >= 1),
    dose_per_m2 REAL NOT NULL CHECK (dose_per_m2 > 0),
    PRIMARY KEY (treatment_id, drug_code, dose_no),
    FOREIGN KEY (treatment_id, drug_code)
        REFERENCES drug_dosing_assumption(treatment_id, drug_code)
);

CREATE TABLE IF NOT EXISTS alternative_drug_assumption (
    treatment_id VARCHAR(32) NOT NULL,
    drug_code VARCHAR(32) NOT NULL,
    alternative_code VARCHAR(32) NOT NULL,
    drug_name TEXT NOT NULL,
    dose_per_m2 REAL NOT NULL CHECK (dose_per_m2 > 0),
    PRIMARY KEY (treatment_id, drug_code, alternative_code),
    FOREIGN KEY (treatment_id, drug_code)
        REFERENCES drug_dosing_assumption(treatment_id, drug_code)
);

CREATE TABLE IF NOT EXISTS drug_pricing_selection (
    hospital_id VARCHAR(16) NOT NULL,
    drug_code VARCHAR(32) NOT NULL,
    record_id TEXT NOT NULL,
    billing_code VARCHAR(32) NOT NULL,
    pricing_model TEXT NOT NULL
        CHECK (pricing_model IN ('package', 'billing_unit')),
    unit_mg REAL NOT NULL CHECK (unit_mg > 0),
    PRIMARY KEY (hospital_id, drug_code, record_id),
    FOREIGN KEY (hospital_id, record_id)
        REFERENCES hospital_price(hospital_id, record_id)
);

CREATE TABLE IF NOT EXISTS drug_administration_override (
    regimen_id VARCHAR(32) NOT NULL,
    phase_no INTEGER NOT NULL,
    administrations INTEGER NOT NULL CHECK (administrations > 0),
    PRIMARY KEY (regimen_id, phase_no),
    FOREIGN KEY (regimen_id, phase_no)
        REFERENCES regimen_phase(regimen_id, phase_no)
);

CREATE TABLE IF NOT EXISTS drug_pricing_fallback (
    fallback_id INTEGER PRIMARY KEY,
    hospital_id VARCHAR(16) NOT NULL,
    payer_name TEXT NOT NULL,
    plan_name TEXT NOT NULL,
    regimen_id VARCHAR(32) NOT NULL,
    treatment_id VARCHAR(32) NOT NULL,
    drug_code VARCHAR(32) NOT NULL,
    pricing_basis TEXT NOT NULL,
    billing_unit_mg REAL NOT NULL CHECK (billing_unit_mg > 0),
    minimum_source_hospitals INTEGER NOT NULL
        CHECK (minimum_source_hospitals > 0),
    limitations TEXT,
    UNIQUE (
        hospital_id,
        payer_name,
        plan_name,
        regimen_id,
        treatment_id,
        drug_code
    ),
    FOREIGN KEY (hospital_id)
        REFERENCES hospital(hospital_id),
    FOREIGN KEY (regimen_id)
        REFERENCES regimen(regimen_id),
    FOREIGN KEY (treatment_id, drug_code)
        REFERENCES drug_dosing_assumption(treatment_id, drug_code)
);

CREATE TABLE IF NOT EXISTS drug_fallback_source (
    fallback_id INTEGER NOT NULL,
    hospital_id VARCHAR(16) NOT NULL,
    PRIMARY KEY (fallback_id, hospital_id),
    FOREIGN KEY (fallback_id)
        REFERENCES drug_pricing_fallback(fallback_id),
    FOREIGN KEY (hospital_id)
        REFERENCES hospital(hospital_id)
);