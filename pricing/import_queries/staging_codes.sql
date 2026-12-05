-- name: create_staging_table
CREATE TEMP TABLE staging_price_codes (
    record_id TEXT NOT NULL,
    code TEXT NOT NULL,
    code_type TEXT NOT NULL,
    code_position INTEGER NOT NULL
);

-- name: insert_staging_codes
INSERT INTO staging_price_codes
(record_id, code, code_type, code_position)
VALUES (?, ?, ?, ?);

-- name: create_staging_index
CREATE INDEX idx_staging_record_id
ON staging_price_codes(record_id);

-- name: drop_staging_table
DROP TABLE staging_price_codes;