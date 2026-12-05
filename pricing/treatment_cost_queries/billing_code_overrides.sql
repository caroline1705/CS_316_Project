-- name: create_overrides_table
CREATE TEMP TABLE billing_code_overrides (
    internal_code TEXT NOT NULL,
    code_type TEXT NOT NULL,
    billing_code TEXT NOT NULL,
    record_id TEXT,
    PRIMARY KEY (internal_code, code_type)
);

-- name: insert_overrides
INSERT INTO billing_code_overrides (
    internal_code,
    code_type,
    billing_code,
    record_id
)
VALUES (?, ?, ?, ?);