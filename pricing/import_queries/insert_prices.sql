-- name: insert_prices
INSERT INTO hospital_price ({columns})
VALUES ({placeholders})
ON CONFLICT(hospital_id, record_id) DO NOTHING;