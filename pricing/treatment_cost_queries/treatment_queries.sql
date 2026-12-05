-- name: get_treatment_cost_components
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
ORDER BY bc.code, p.record_id;

-- name: count_treatment_mappings
SELECT COUNT(*)
FROM treatment_billing_code
WHERE treatment_id = ?;

-- name: get_treatment_billing_mappings
SELECT
    treatment_id,
    code,
    code_type,
    component_name,
    units_per_cycle,
    billing_frequency
FROM treatment_billing_code
WHERE treatment_id = ?
ORDER BY code, code_type;