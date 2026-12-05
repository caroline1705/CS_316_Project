SELECT
    pc.code,
    pc.code_type,
    p.description,
    COUNT(*) AS num_records,
    MIN(p.gross_charge) AS minimum_gross,
    MAX(p.gross_charge) AS maximum_gross
FROM hospital_price p
JOIN hospital_price_code pc
    ON p.price_id = pc.price_id
WHERE p.hospital_id = ?
    AND UPPER(p.description) LIKE ?
    AND UPPER(COALESCE(p.description, '')) NOT LIKE '%STUDY%'
GROUP BY pc.code, pc.code_type, p.description
ORDER BY pc.code, p.description;