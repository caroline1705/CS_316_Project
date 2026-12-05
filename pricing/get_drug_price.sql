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
    AND COALESCE(p.modifiers, '') = '';