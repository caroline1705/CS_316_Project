SELECT
    pc.code,
    pc.code_type,
    p.description,
    p.gross_charge,
    p.discounted_cash,
    p.negotiated_dollar,
    p.payer_name,
    p.plan_name,
    p.setting
FROM hospital_price_code pc
JOIN hospital_price p
    ON pc.price_id = p.price_id
WHERE p.hospital_id = ?
    AND UPPER(pc.code) = ?
ORDER BY p.payer_name, p.plan_name;