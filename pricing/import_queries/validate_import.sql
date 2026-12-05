-- name: check_hospital
SELECT hospital_id
FROM hospital
WHERE hospital_id = ?;

-- name: count_existing_prices
SELECT COUNT(*)
FROM hospital_price
WHERE hospital_id = ?;