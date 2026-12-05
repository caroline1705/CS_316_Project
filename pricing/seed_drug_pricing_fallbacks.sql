INSERT INTO drug_pricing_fallback (fallback_id, hospital_id, payer_name, plan_name, regimen_id, treatment_id, drug_code, pricing_basis, billing_unit_mg, minimum_source_hospitals, limitations)
VALUES (1, 'UNC', 'BCBS NC', 'Blue Select/HMO/PPO', 'CRC_FOLFOX', 'FOLFOX', 'J9263', 'cross_hospital_median', 0.5, 4, 'UNC publishes oxaliplatin pricing records, but their reimbursement units cannot be reliably established. This estimate uses the median normalized price from four other hospitals. Source insurance plans and pricing methodologies differ, and reimbursement units are assumed. This is not a published UNC negotiated price.')
ON CONFLICT DO NOTHING;

INSERT INTO drug_fallback_source (fallback_id, hospital_id)
VALUES (1, 'DUKE')
ON CONFLICT DO NOTHING;

INSERT INTO drug_fallback_source (fallback_id, hospital_id)
VALUES (1, 'WFB')
ON CONFLICT DO NOTHING;

INSERT INTO drug_fallback_source (fallback_id, hospital_id)
VALUES (1, 'LEVINE')
ON CONFLICT DO NOTHING;

INSERT INTO drug_fallback_source (fallback_id, hospital_id)
VALUES (1, 'ECU')
ON CONFLICT DO NOTHING;
