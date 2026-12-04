"""Run the integrated prototype: python prototype/app.py."""
import argparse
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'household')]

from flask import jsonify, request, render_template
from jinja2 import ChoiceLoader, FileSystemLoader
from werkzeug.exceptions import HTTPException
from prototype.init_db import DEFAULT_DB, PRICE_TABLES
from prototype.address import load_addresses
from prototype.comparison import CANCER_NAMES, DEMO_DATE, HOSPITAL_IDS, PROFILES, compare, rows
from assistance import assistance as assistance_backend
import household.app as household_api
from pricing.treatment_cost import calculate_preliminary_regimen_cost
from pricing.drug_cost import SELECTED_DRUG_RECORDS
SUPPORTED_REAL_PRICING_REGIMENS = [
    "BREAST_ACT_H",
    "LUNG_CRT_DURVA",
    "CRC_FOLFOX",
    "PROSTATE_RT_ADT",
    "DLBCL_RCHOP"
]

app = household_api.app
app.jinja_loader = ChoiceLoader([FileSystemLoader(HERE / 'templates'), app.jinja_loader])
app.static_folder = str(HERE / 'static')
app.config.update(DATABASE=DEFAULT_DB, MAX_CONTENT_LENGTH=64 * 1024)
app.json.sort_keys = False
original_household_page = app.view_functions['household_page']


def configure_database(database=DEFAULT_DB):
    database = Path(database).resolve(strict=True)
    app.config['DATABASE'] = database
    household_api.DB = database
    assistance_backend.DB = database
    return database


@contextmanager
def connect():
    conn = sqlite3.connect(Path(app.config['DATABASE']).as_uri() + '?mode=rw', uri=True)
    try:
        yield conn
    finally:
        conn.close()


def prices(conn):
    return [{**row, 'source_table': table, 'fictional': True, 'unit': 'USD per complete regimen course'}
            for table in PRICE_TABLES for row in rows(conn, 'SELECT * FROM ' + table)]


def prototype_page():
    return render_template('prototype.html')


app.view_functions['household_page'] = prototype_page
app.add_url_rule('/household', 'original_household_page', original_household_page)


@app.get('/api/addresses')
def addresses():
    return jsonify(load_addresses(HOSPITAL_IDS))


@app.get('/api/addresses/<address_id>')
def address(address_id):
    row = next((r for r in load_addresses(HOSPITAL_IDS) if r['address_id'] == address_id), None)
    if row is None:
        return jsonify(error='Unknown predefined address'), 404
    return jsonify(**row, source='Predetermined test distances (not a map lookup)')


@app.get('/api/assistance-subtypes')
def assistance_subtypes():
    cancer = request.args.get('cancer')
    if cancer not in CANCER_NAMES:
        return jsonify(error='Select a supported diagnosis'), 400
    with connect() as conn:
        subtypes = conn.execute('SELECT DISTINCT cancer_subtype FROM assistance_program_cancer '
                                'WHERE cancer_type=? AND cancer_subtype IS NOT NULL '
                                "AND cancer_subtype<>'' ORDER BY cancer_subtype", (CANCER_NAMES[cancer],)).fetchall()
    return jsonify([row[0] for row in subtypes])


@app.get('/api/prototype-info')
def prototype_info():
    with connect() as conn:
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
        counts = {table: conn.execute('SELECT COUNT(*) FROM "' + table.replace('"', '""') + '"').fetchone()[0]
                  for table in tables}
        return jsonify(snapshot=DEMO_DATE, source='Live API responses from the local SQLite database; team SQL seeds',
                       counts=counts, fictionalPrices=prices(conn), fictionalHospitalRules=PROFILES,
                       fictionalAddresses=load_addresses(HOSPITAL_IDS), hospitalIds=HOSPITAL_IDS)



@app.get('/api/real-pricing')
def real_pricing():
    regimen_id = request.args.get('regimen')
    hospital_id = request.args.get('hospital')
    payer_name = request.args.get('payer')
    plan_name = request.args.get('plan')

    if not regimen_id or not hospital_id or not payer_name or not plan_name:
        return jsonify(
            error='regimen, hospital, payer, and plan are required'
        ), 400

    if regimen_id not in SUPPORTED_REAL_PRICING_REGIMENS:
        return jsonify(
            error='Real pricing estimates are not yet supported for this regimen'
        ), 404

    pricing_key = (hospital_id, payer_name, plan_name)

    if pricing_key not in SELECTED_DRUG_RECORDS:
        return jsonify(
            error='Real pricing estimates are not yet available for this hospital and insurance plan'
        ), 404

    result = calculate_preliminary_regimen_cost(
        regimen_id=regimen_id,
        hospital_id=hospital_id,
        payer_name=payer_name,
        plan_name=plan_name
    )

    if not result["phases"]:
        return jsonify(error='No matching regimen found'), 404

    if not any(
        phase["components"] for phase in result["phases"]
    ):
        return jsonify(error='No matching pricing records found'), 404

    pricing_sources = {
        "UNC": "Published UNC Hospitals price transparency data",
        "DUKE": "Published Duke Hospital price transparency data",
        "WFB": "Published North Carolina Baptist Hospital price transparency data",
        "LEVINE": "Published Carolinas Medical Center price transparency data",
        "ECU": "Published ECU Health Medical Center and Beaufort campus price transparency data (campus-specific applicability and billing classification are unverified)"
    }

    result["source"] = pricing_sources.get(
        hospital_id,
        f"Published {hospital_id} hospital price transparency data"
    )


    result["pricing_limitations"] = [
        "Estimates use hospital-specific reference insurance plans rather than the patient's actual insurance coverage.",
        "Reference insurance plans are not necessarily equivalent across hospitals.",
        "Estimates represent modeled treatment components rather than comprehensive treatment costs.",
        "Additional administration, supportive care, diagnostic, and other medical expenses may apply.",
        "Drug reimbursement units and package-based pricing assumptions are not independently verified.",
        "Estimates do not represent patient-specific out-of-pocket costs."
    ]

    if regimen_id == "CRC_FOLFOX" and hospital_id in ("UNC", "LEVINE"):
        result["pricing_limitations"].append(
            "The reimbursement basis for published fluorouracil prices is unverified and may contribute to substantial differences between hospitals."
        )

    return jsonify(result)



@app.get('/api/real-pricing-options')
def real_pricing_options():
    options = []

    for regimen_id in SUPPORTED_REAL_PRICING_REGIMENS:
        for hospital_id, payer_name, plan_name in SELECTED_DRUG_RECORDS:
            options.append({
                "regimen_id": regimen_id,
                "hospital_id": hospital_id,
                "payer_name": payer_name,
                "plan_name": plan_name
            })

    return jsonify(options)


PRICING_SOURCES = {
    "UNC": "UNC Hospitals price transparency data",
    "DUKE": "Duke Hospital price transparency data",
    "WFB": "North Carolina Baptist Hospital price transparency data",
    "LEVINE": "Carolinas Medical Center price transparency data",
    "ECU": "ECU Health Medical Center price transparency data",
}


def published_prices(regimen_id):
    """Full-course published-price range per hospital for one regimen (empty if unsupported)."""
    found = {}
    if regimen_id not in SUPPORTED_REAL_PRICING_REGIMENS:
        return found
    for hospital_id, payer_name, plan_name in SELECTED_DRUG_RECORDS:
        try:
            r = calculate_preliminary_regimen_cost(regimen_id=regimen_id, hospital_id=hospital_id,
                                                   payer_name=payer_name, plan_name=plan_name)
        except Exception:
            continue
        low = r.get('supplemented_combined_minimum', r.get('combined_minimum'))
        high = r.get('supplemented_combined_maximum', r.get('combined_maximum'))
        if low is not None and high is not None:
            found[hospital_id] = {'min': low, 'max': high,
                                  'source': PRICING_SOURCES.get(hospital_id, hospital_id) + f' ({payer_name} reference plan)'}
    return found


@app.post('/api/compare')
def comparison():
    profile = request.get_json()
    published = published_prices((profile or {}).get('regimen'))
    with connect() as conn:
        result = compare(conn, profile, prices(conn), {r['address_id'] for r in load_addresses(HOSPITAL_IDS)}, published)
    return jsonify(result), 400 if result['errors'] else 200


@app.after_request
def api_cache(response):
    if request.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


@app.errorhandler(HTTPException)
def http_error(error):
    if request.path.startswith('/api/'):
        return jsonify(error=error.description), error.code
    return error


@app.errorhandler(sqlite3.Error)
def database_error(error):
    app.logger.error('Database request failed: %s', error)
    return jsonify(error='The local database is unavailable. Run prototype/init_db.py, then restart the app.'), 503


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=5001)
    args = parser.parse_args()
    try:
        configure_database()
    except FileNotFoundError:
        parser.exit(1, 'Database not initialized. Run prototype/init_db.py before starting the app.\n')
    print(f'CureBase: http://127.0.0.1:{args.port}', flush=True)
    app.run(host='127.0.0.1', port=args.port, debug=False)
