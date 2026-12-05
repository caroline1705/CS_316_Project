-- name: get_drug_dosing_assumptions
SELECT
    treatment_id,
    drug_code,
    drug_name,
    dose_per_m2,
    dose_per_kg,
    fixed_dose_mg,
    loading_dose_per_kg,
    maintenance_dose_per_kg,
    target_auc,
    maximum_dose_mg
FROM drug_dosing_assumption
ORDER BY rowid;


-- name: get_separate_doses
SELECT
    treatment_id,
    drug_code,
    dose_no,
    dose_per_m2
FROM drug_separate_dose
ORDER BY treatment_id, drug_code, dose_no;


-- name: get_alternative_drug_assumptions
SELECT
    treatment_id,
    drug_code,
    alternative_code,
    drug_name,
    dose_per_m2
FROM alternative_drug_assumption;


-- name: get_selected_drug_records
SELECT
    s.hospital_id,
    p.payer_name,
    p.plan_name,
    s.drug_code,
    s.record_id,
    s.billing_code,
    s.pricing_model,
    s.unit_mg
FROM drug_pricing_selection AS s
JOIN hospital_price AS p
    ON s.hospital_id = p.hospital_id
    AND s.record_id = p.record_id
ORDER BY s.rowid;


-- name: get_drug_pricing_fallbacks
SELECT
    fallback_id,
    hospital_id,
    payer_name,
    plan_name,
    regimen_id,
    treatment_id,
    drug_code,
    pricing_basis,
    billing_unit_mg,
    minimum_source_hospitals,
    limitations
FROM drug_pricing_fallback
ORDER BY fallback_id;


-- name: get_fallback_sources
SELECT
    fallback_id,
    hospital_id
FROM drug_fallback_source
ORDER BY rowid;


-- name: get_breast_drug_schedule
SELECT
    rp.treatment_id,
    COALESCE(
        dao.administrations,
        rp.num_cycles
    ) AS administrations
FROM regimen_phase AS rp
LEFT JOIN drug_administration_override AS dao
    ON rp.regimen_id = dao.regimen_id
    AND rp.phase_no = dao.phase_no
WHERE rp.regimen_id = ?
    AND EXISTS (
        SELECT 1
        FROM drug_dosing_assumption AS d
        WHERE d.treatment_id = rp.treatment_id
    )
ORDER BY rp.phase_no;