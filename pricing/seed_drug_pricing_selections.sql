INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9000', '60266', 'J9000', 'package', 50)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9075', '60615', 'J9075', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9267', '60440', 'J9267', 'package', 300)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9355', '59731', 'J9355', 'package', 150)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9045', '62155', 'J9045', 'package', 600)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9173', '59736', 'J9173', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J0640', '60189', 'J0640', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9190', '63217', 'J9190', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9217', '60504', 'J9217', 'package', 22.5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9312', '60156', 'J9312', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('UNC', 'J9370', '59315', 'J9370', 'package', 2)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9000', '102bdcd16aab1c6926279e4c2186310689fda47627e5b6aa68c0e212e7a9cc96', 'J9000', 'package', 50)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9075', '1706da6df4c76a6b78d98888026895221204d8a804e44e73ca2c5779dd4d6f7f', 'J9075', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9267', '3f04bdd7c72d38acadccecbc0deed47d77e4462f83ec78a21c2bdb5b821a5341', 'J9267', 'package', 300)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9355', '43dda269c6753bd62456855df0e376a73ce14b63d95c3532471a496549680823', 'J9355', 'package', 150)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9045', '091453ea3d3bba20b5adfa05c0b047983b6d5db1ad584972a6af13788f841d7a', 'J9045', 'package', 600)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9173', '42be8359fd0a1ddefcd9d63449652c45c1d36e09a3f4a67413e84662340ddcce', 'J9173', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9263', '0a50d1cdbb37baa68b8c578653a8a26e461888f260132a57217fb4b32e9acd87', 'J9263', 'package', 100)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J0640', '6d65b384fc2b3cd3d3dfb689398ef1a2d5fbe924476b50832c552462a9e82c57', 'J0640', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9190', '1e0c0e69daab8aef8b1da95ae0041efc3e2b90c8a7799888ccdc6578c3dcd702', 'J9190', 'billing_unit', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9217', '313371c3236f1a0ebad48c0f6e4c2478ab8057dad11b0b91b7872ec23deb4222', 'J9217', 'package', 22.5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9312', 'a2aad2792ef921e802c29373f8df5d9c6f92f30d92e869d9cd04e42bb5154b94', 'J9312', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('DUKE', 'J9370', 'ab4b97f4a253e7e32638992484ddc46b644881df2c9bf2c4ea858094efb79e5d', 'J9370', 'package', 2)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9000', '06ea5ce4aee3076312561b056011a2ab97b5a6434a895e784c029fe623074d5d', 'J9000', 'billing_unit', 10)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9075', '80763a585f50e442e6acff1231cb434f860550523d12d176f0eddeec72d41695', 'J9076', 'billing_unit', 5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9267', 'd208982116d48faccc018871a7b26d2f69f0fff60205e77611c3a184677290ab', 'J9267', 'billing_unit', 1)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9355', 'eefa7d32597ade4a351c1b3c100d52b4673b38b25f81ba04618f22883d673806', 'J9355', 'billing_unit', 10)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9045', 'e559a22c1749cd2d895c10f87d2f6aa4ef145a4ae57d5a6421055426b7173817', 'J9045', 'billing_unit', 50)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9173', '13ca5d7838a5bc9724fb5ccb16bae3a9366903009594c1005c765e70701c1dfc', 'J9173', 'billing_unit', 10)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9263', 'c23da6859ba6757b595f3f89c0af0265bb0a3b3b1782ab27ce62d6d4bcf2806b', 'J9263', 'billing_unit', 0.5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J0640', '647135b069f68037ffba73e90dd117d1e2049cbd0909b534f9095bfdb57bc514', 'J0641', 'billing_unit', 0.5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9190', 'ead6bf94541d1bb3c440f14e714017c367ef8a185538b594f61cc1c528aeab47', 'J9190', 'billing_unit', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9217', '92b83b6246caf01b19a70e8118ce9cf341b0a7622f62f780c0e598072535782d', 'J9217', 'billing_unit', 7.5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9312', '39e9eb842ecc1006fa467f38380afbd7607f645b46c6e3c620f18e56116fa481', 'J9312', 'billing_unit', 10)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('WFB', 'J9370', '47708ea4c2c7bac8390e19932aa0d629f3e2e0507632236357dfc83206e129b2', 'J9370', 'billing_unit', 1)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9000', '9d49b764b30528ee79e416b5d8e94f6594819466abbdf9ab6ba27950f1ceaf5d', 'J9000', 'package', 50)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9075', '1323b2f1c7d59d4cb53105b2dae9e2d718552e2198b5737ad6ef36658d923cd4', 'J9075', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9267', '0d68abe528129639dcfa9ee5d46aaa0a4715d84b6871bed0dfe35f65c0cc66ad', 'J9267', 'package', 300)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9355', '7df3ba3d6fce9af83a3dd7eb35339b8dc186122ac5afb87e22f5196f4c4aa413', 'J9355', 'package', 150)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9045', '29c82f8816e77827f5e2095df3cdadc789c2d24fd9cd364131d2f7d74933d8de', 'J9045', 'package', 600)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9173', '77dbc97cc665fd842a22c0b2b87e4997da010c3807e1d5eda10b735f1ff99e63', 'J9173', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9263', '05df52f7c44c22ecf0915a02bc38bb937ed5db5869d5749179da5b4a11d2b3c7', 'J9263', 'package', 100)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J0640', 'ea46fd06edd4eca4b1701ad6f99f40cb7fed0b7a961e34d93857f35665dc1b98', 'J0640', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9190', '01ea8c473eb3590c3649ed40e8bf88a4ba08515b100c6a28ffb1ead4038f6ec4', 'J9190', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9217', 'd00b9a15f5cf5d0bb0be39f1ba9a7c5672062c9ca44582247b32efc20e1c3e43', 'J9217', 'package', 22.5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9312', '2ed1ca9487a7b88f27e9dccb6936a7d01cb7bbce67d3cd907f74d78aede7ce70', 'J9312', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('LEVINE', 'J9370', '09fe4f8c0120abe2d04bc8427b98359fd1bc282565a4d508e3fbd02f798026ab', 'J9370', 'package', 2)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9000', '2a28f51b2cbdeeff6f0e8585c76eb383bbddbf775b5a96d13b1bfe8b47bc223b', 'J9000', 'package', 50)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9075', '470e1b495840c7000e29111647a174df9e30545a5993561ccdb08759d9fb0477', 'J9075', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9267', 'ba9b2efeb29a3341ca3a33e7e42541f2bd001b1512d697085e3812812a628723', 'J9267', 'package', 100.2)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9355', '13a69e9782bead1a83f1ee0c754c05d1a825d2a9ce379bcf449cc5afb93453e4', 'J9355', 'package', 150)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9045', 'f3a5da47380f342d9d5f69396c2b3d35fa8b27aeb39915503c6340cb64c56752', 'J9045', 'package', 150)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9173', 'ba7bcbcbd774d32f99815de755dc6a7a916b73aea7644cb38ea36f8189b2021c', 'J9173', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9263', 'c5b3a22942af8e16f3a6eee4f15c6581acc7ff408d26031fd617bce2c4ae529c', 'J9263', 'package', 100)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J0640', '07a847251db03258eae99680d634ca7f0c9e393a3d3edce304781a9104d94eee', 'J0640', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9190', 'f68555e377ede6c3e59c043eb9257e6f240a39b888b2a89a42df4f958a7dbd99', 'J9190', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9217', 'e60ae49785e2ac58825c15682f1e9d4dd60f187381be2374d0ff49b98478b70c', 'J9217', 'package', 22.5)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9312', 'f2e0944b216544bd69374f41bef134832158f53f783eef680dcc72875d41d462', 'J9312', 'package', 500)
ON CONFLICT DO NOTHING;

INSERT INTO drug_pricing_selection (hospital_id, drug_code, record_id, billing_code, pricing_model, unit_mg)
VALUES ('ECU', 'J9370', '17eea095a7c625fe6b0597e47e5e102aa6760300aace751d70c29e6eada07d6a', 'J9370', 'package', 2)
ON CONFLICT DO NOTHING;
