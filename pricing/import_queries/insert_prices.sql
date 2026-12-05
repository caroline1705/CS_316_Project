-- name: insert_prices
INSERT INTO hospital_price (
    record_id,
    hospital_id,
    source_file,
    source_row,
    description,
    billing_class,
    setting,
    drug_unit_of_measurement,
    drug_type_of_measurement,
    payer_name,
    plan_name,
    modifiers,
    negotiated_algorithm,
    count_raw,
    pricing_methodology,
    additional_notes,
    gross_charge,
    discounted_cash,
    negotiated_dollar,
    negotiated_percentage,
    median_amount,
    percentile_10,
    percentile_90,
    minimum_charge,
    maximum_charge
)
VALUES (
    ?, ?, ?, ?, ?,
    ?, ?, ?, ?, ?,
    ?, ?, ?, ?, ?,
    ?, ?, ?, ?, ?,
    ?, ?, ?, ?, ?
)
ON CONFLICT(hospital_id, record_id) DO NOTHING;