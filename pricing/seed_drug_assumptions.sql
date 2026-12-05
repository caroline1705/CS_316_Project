INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('AC', 'J9000', 'Doxorubicin', 60, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('AC', 'J9075', 'Cyclophosphamide', 600, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('PACLITAXEL', 'J9267', 'Paclitaxel', 175, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('TRASTUZUMAB', 'J9355', 'Trastuzumab', NULL, NULL, NULL, 8, 6, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('LUNG_CRT', 'J9045', 'Carboplatin', NULL, NULL, NULL, NULL, NULL, 2, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('LUNG_CRT', 'J9267', 'Paclitaxel', 45, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('DURVALUMAB', 'J9173', 'Durvalumab', NULL, NULL, 1500, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('FOLFOX', 'J9263', 'Oxaliplatin', 85, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('FOLFOX', 'J0640', 'Leucovorin', 400, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('FOLFOX', 'J9190', 'Fluorouracil', NULL, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('ADT', 'J9217', 'Leuprolide', NULL, NULL, 22.5, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('R_CHOP', 'J9312', 'Rituximab', 375, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('R_CHOP', 'J9075', 'Cyclophosphamide', 750, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('R_CHOP', 'J9000', 'Doxorubicin', 50, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('R_CHOP', 'J9370', 'Vincristine', 1.4, NULL, NULL, NULL, NULL, NULL, 2)
ON CONFLICT DO NOTHING;

INSERT INTO drug_dosing_assumption (treatment_id, drug_code, drug_name, dose_per_m2, dose_per_kg, fixed_dose_mg, loading_dose_per_kg, maintenance_dose_per_kg, target_auc, maximum_dose_mg)
VALUES ('RITUXIMAB', 'J9312', 'Rituximab', 375, NULL, NULL, NULL, NULL, NULL, NULL)
ON CONFLICT DO NOTHING;

INSERT INTO drug_separate_dose (treatment_id, drug_code, dose_no, dose_per_m2)
VALUES ('FOLFOX', 'J9190', 1, 400)
ON CONFLICT DO NOTHING;

INSERT INTO drug_separate_dose (treatment_id, drug_code, dose_no, dose_per_m2)
VALUES ('FOLFOX', 'J9190', 2, 2400)
ON CONFLICT DO NOTHING;

INSERT INTO alternative_drug_assumption (treatment_id, drug_code, alternative_code, drug_name, dose_per_m2)
VALUES ('FOLFOX', 'J0640', 'J0641', 'Levoleucovorin', 200)
ON CONFLICT DO NOTHING;


INSERT INTO drug_administration_override (
    regimen_id,
    phase_no,
    administrations
)
SELECT
    regimen_id,
    phase_no,
    6
FROM regimen_phase
WHERE treatment_id = 'LUNG_CRT'
ON CONFLICT DO NOTHING;
