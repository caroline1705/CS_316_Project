-- name: check_unmatched_codes
SELECT COUNT(*)
FROM staging_price_codes s
LEFT JOIN hospital_price p
    ON s.record_id = p.record_id
    AND p.hospital_id = ?
WHERE p.price_id IS NULL;

-- name: insert_price_codes
INSERT INTO hospital_price_code
(price_id, code, code_type, code_position)
SELECT p.price_id, s.code, s.code_type, s.code_position
FROM staging_price_codes s
JOIN hospital_price p
    ON s.record_id = p.record_id
    AND p.hospital_id = ?
ON CONFLICT(price_id, code, code_type, code_position)
DO NOTHING;