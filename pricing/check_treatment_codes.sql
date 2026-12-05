SELECT
    pc.code,
    pc.code_type,
    p.description,
    COUNT(*) AS num_records,
    MIN(p.gross_charge) AS minimum_gross,
    MAX(p.gross_charge) AS maximum_gross
FROM hospital_price_code pc
JOIN hospital_price p
    ON pc.price_id = p.price_id
WHERE p.hospital_id = ?
    AND pc.code = ?
GROUP BY pc.code, pc.code_type, p.description
ORDER BY num_records DESC;