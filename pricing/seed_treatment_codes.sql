INSERT or IGNORE INTO treatment_billing_code (
    treatment_id,
    code,
    code_type,
    component_name,
    units_per_cycle
)
VALUES (
    'PACLITAXEL',
    '96413',
    'CPT',
    'Initial IV chemotherapy administration',
    NULL
),
(
    'PACLITAXEL',
    'J9267',
    'HCPCS',
    'Paclitaxel injection, 1 mg',
    NULL
),
(
    'AC',
    'J9000',
    'HCPCS',
    'Doxorubicin injection',
    NULL
),
(   'AC', 
    'J9075', 
    'HCPCS', 
    'Cyclophosphamide injection', 
    NULL
),
(   'AC', 
    '96413', 
    'CPT', 
    'Initial IV chemotherapy administration (candidate)', 
    NULL
),
(
    'TRASTUZUMAB',
    'J9355',
    'HCPCS',
    'Trastuzumab injection',
    NULL
),
(   'TRASTUZUMAB', 
    '96413', 
    'CPT', 
    'Initial IV administration (candidate)', 
    NULL
),
(
    'BREAST_RT', 
    '77300', 
    'CPT', 
    'Basic radiation dosimetry (candidate)', 
    NULL
),
(   'BREAST_RT', 
    '77336', 
    'CPT', 
    'Continuing medical physics consultation (candidate)', 
    NULL
),
(   'BREAST_RT', 
    '77412', 
    'CPT', 
    'Complex radiation treatment delivery (candidate)', 
    NULL
);




INSERT OR IGNORE INTO treatment_billing_code (
    treatment_id,
    code,
    code_type,
    component_name,
    units_per_cycle,
    billing_frequency
)
VALUES
    ('LUNG_CRT', '77300', 'CPT',
        'Basic radiation dosimetry', NULL, 'per_calculation'),

    ('LUNG_CRT', '77336', 'CPT',
        'Continuing medical physics consultation', NULL, 'periodic'),

    ('LUNG_CRT', '77412', 'CPT',
        'Radiation treatment delivery (candidate)', NULL, 'per_fraction'),

    ('LUNG_CRT', '96413', 'CPT',
        'Initial IV chemotherapy administration', NULL, 'per_chemo_encounter'),

    ('LUNG_CRT', '96417', 'CPT',
        'Additional sequential chemotherapy infusion', NULL, 'per_chemo_encounter'),

    ('LUNG_CRT', 'J9045', 'HCPCS',
        'Carboplatin injection', NULL, 'dose_dependent'),

    ('LUNG_CRT', 'J9267', 'HCPCS',
        'Paclitaxel injection', NULL, 'dose_dependent'),

    ('DURVALUMAB', '96413', 'CPT',
        'Initial IV immunotherapy administration (candidate)', NULL, 'per_encounter'),

    ('DURVALUMAB', 'J9173', 'HCPCS',
        'Durvalumab injection', NULL, 'dose_dependent'),

    ('FOLFOX', '96413', 'CPT',
        'Initial IV chemotherapy administration', NULL, 'per_cycle'),

    ('FOLFOX', '96416', 'CPT',
        'Prolonged chemotherapy infusion using portable pump', NULL, 'per_cycle'),

    ('FOLFOX', '96523', 'CPT',
        'Port irrigation or maintenance (candidate)', NULL, 'conditional'),

    ('FOLFOX', 'J9263', 'HCPCS',
        'Oxaliplatin injection', NULL, 'dose_dependent'),

    ('FOLFOX', 'J0640', 'HCPCS',
        'Leucovorin calcium injection', NULL, 'dose_dependent'),

    ('FOLFOX', 'J9190', 'HCPCS',
        'Fluorouracil injection', NULL, 'dose_dependent'),

    ('ADT', '96402', 'CPT',
        'Hormonal antineoplastic administration', NULL, 'per_encounter'),

    ('ADT', 'J9217', 'HCPCS',
        'Leuprolide acetate depot injection', NULL, 'dose_dependent'),

    ('PROSTATE_RT', '77300', 'CPT',
        'Basic radiation dosimetry', NULL, 'per_calculation'),

    ('PROSTATE_RT', '77336', 'CPT',
        'Continuing medical physics consultation', NULL, 'periodic'),

    ('PROSTATE_RT', '77386', 'CPT',
        'Complex IMRT treatment delivery (candidate)', NULL, 'per_fraction'),

    ('R_CHOP', '96413', 'CPT',
        'Initial IV chemotherapy administration', NULL, 'per_encounter'),

    ('R_CHOP', '96417', 'CPT',
        'Additional sequential chemotherapy infusion', NULL, 'per_cycle'),

    ('R_CHOP', 'J9312', 'HCPCS',
        'Rituximab injection', NULL, 'dose_dependent'),

    ('R_CHOP', 'J9075', 'HCPCS',
        'Cyclophosphamide injection', NULL, 'dose_dependent'),

    ('R_CHOP', 'J9000', 'HCPCS',
        'Doxorubicin injection', NULL, 'dose_dependent'),

    ('R_CHOP', 'J9370', 'HCPCS',
        'Vincristine injection', NULL, 'dose_dependent'),

    ('RITUXIMAB', '96413', 'CPT',
        'Initial IV rituximab administration', NULL, 'per_encounter'),

    ('RITUXIMAB', 'J9312', 'HCPCS',
        'Rituximab injection', NULL, 'dose_dependent');