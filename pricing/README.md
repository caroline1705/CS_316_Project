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