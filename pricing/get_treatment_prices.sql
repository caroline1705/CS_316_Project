SELECT
    p.record_id,
    p.hospital_id,
    p.description,
    c.code,
    c.code_type,
    p.billing_class,
    p.setting,
    p.modifiers,
    p.payer_name,
    p.plan_name,
    p.gross_charge,
    p.discounted_cash,
    p.negotiated_dollar,
    p.negotiated_percentage,
    p.negotiated_algorithm,
    p.pricing_methodology,
    p.additional_notes
FROM hospital_price p
JOIN hospital_price_code c
    ON p.price_id = c.price_id
WHERE p.hospital_id = :hospital_id
    AND c.code = :code
    AND (:code_type IS NULL OR c.code_type = :code_type)
    AND (:payer_name IS NULL OR p.payer_name = :payer_name)
    AND (:plan_name IS NULL OR p.plan_name = :plan_name)
ORDER BY p.payer_name, p.plan_name, p.record_id;