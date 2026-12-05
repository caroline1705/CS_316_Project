SELECT
    phase_no,
    treatment_id,
    num_cycles,
    visits_per_cycle
FROM regimen_phase
WHERE regimen_id = ?
ORDER BY phase_no;