-- name: get_regimen_treatments
SELECT
    r.regimen_id,
    r.name AS regimen_name,
    rp.phase_no,
    rp.treatment_id,
    t.name AS treatment_name,
    t.modality,
    rp.start_week,
    rp.cycle_length_days,
    rp.num_cycles,
    rp.visits_per_cycle
FROM regimen r
JOIN regimen_phase rp
    ON r.regimen_id = rp.regimen_id
JOIN treatment t
    ON rp.treatment_id = t.treatment_id
WHERE r.regimen_id = ?
ORDER BY rp.phase_no;