The hospital pricing module is finished and has been pushed to main. It supports all five cancer regimens across all five hospitals.

To run the updated application, pull the latest changes:

```bash
git pull origin main
```

If you already have a `household/curebase.db` file, back it up before proceeding. If you don't have one, extract the new pricing database from the project root:

```bash
gzip -dk household/curebase.db.gz
```

Then start the application:

```bash
python prototype/app.py
```

Open http://localhost:5001 in your browser.

Please do not reinitialize the household pricing database, since the compressed database already contains all of the processed hospital pricing data and treatment billing code mappings.

All 25 hospital-regimen combinations passed backend and API validation, and the frontend was successfully tested after merging everyone's latest changes.



### Drug Pricing Database Initialization

Drug dosing assumptions, hospital-specific pricing selections, billing units, administration overrides, and pricing fallback configurations are stored in relational database tables.

After downloading and extracting the provided database, or updating an existing populated database, run the following command from the project root:

```bash
python -m pricing.init_drug_assumptions
```

This migration creates and populates the drug assumption tables without deleting or modifying existing hospital pricing records. It can safely be executed multiple times.

When building the database from scratch, initialize the household database, import the hospital pricing datasets, and load the treatment billing code mappings before running this migration.

To verify pricing functionality, run:

```bash
python -m pricing.test_pricing_regression
```

The regression test compares pricing results across all five hospitals and five cancer regimens against the original pricing implementation.