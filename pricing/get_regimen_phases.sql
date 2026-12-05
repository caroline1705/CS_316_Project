SELECT
    rp.phase_no,
    rp.treatment_id,
    rp.num_cycles,
    rp.visits_per_cycle,
    COALESCE(
        dao.administrations,
        rp.num_cycles
    ) AS drug_administrations
FROM regimen_phase AS rp
LEFT JOIN drug_administration_override AS dao
    ON rp.regimen_id = dao.regimen_id
    AND rp.phase_no = dao.phase_no
WHERE rp.regimen_id = ?
ORDER BY rp.phase_no;