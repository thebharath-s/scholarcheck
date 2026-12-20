# ScholarCheck

## Project overview

ScholarCheck is a small web application that gives students preliminary guidance about scholarship and government-scheme eligibility. Students enter their details once, and the app compares the answers with scheme rules stored in SQLite.

The project is a prototype based on the accompanying project report. It does not submit scholarship applications or make official eligibility decisions.

## Features

- One student form for course, admission, category, income, marks, disability, domicile, and related eligibility details.
- A rule engine with three outcomes: **Eligible**, **More information needed**, and **Not eligible**.
- Reasons that show which rules passed, failed, or could not be checked from the supplied information.
- Scheme benefits, generally required documents, application and official-source links, and last-verified dates.
- An administrator module to add and edit schemes and rules, activate or deactivate schemes, and keep a change log for scheme and rule edits.
- CSRF protection for form submissions.
- Student answers are used for the current request and are not stored in the database.

## Tech stack

- Python 3.9 or newer
- Flask and Flask-WTF
- SQLite
- HTML, CSS, and vanilla JavaScript
- pytest

The app does not load `.env` files itself. Configure environment variables in the shell or deployment configuration.

## Folder structure

```text
app/
  __init__.py          Flask application factory and security configuration
  auth.py              Administrator password hashing and verification
  database.py          SQLite connection, schema setup, and initial seeding
  engine.py            Eligibility evaluation and result ordering
  routes.py            Student and administrator routes
  validation.py        Server-side input validation
  static/
    css/styles.css
    js/main.js
  templates/
data/
  schema.sql           SQLite schema
  schemes_seed.json    Five schemes and their rules
  seed.py              Safe seed command; --force replaces existing seed data
deploy/
  pythonanywhere_wsgi.py
tests/
  test_database.py
  test_engine.py
  test_profiles.py
  test_routes.py
  test_run.py
  test_validation.py
docs/
  Scholarship_Eligibility_Checker_Report_v2.pdf
instance/               Local SQLite database (ignored by Git)
run.py                  Local development server
```

## Local setup and run

From the project directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python data/seed.py
.venv/bin/python run.py
```

Open [http://127.0.0.1:5050](http://127.0.0.1:5050). The app creates its instance directory and initializes/seeds the database when it starts. Existing scheme data and rules are preserved by ordinary seeding. To intentionally replace seeded scheme content and rules:

```sh
.venv/bin/python data/seed.py --force
```

## Environment variables

| Variable | Purpose | Local default / example |
|---|---|---|
| `SECRET_KEY` | Flask session signing key. Required in production. | Use a long, random value; never commit it. |
| `ADMIN_PASSWORD` | Password for the initial administrator. Required in production. | Set a strong, unique value; never commit it. |
| `FLASK_DEBUG` | Enables the local debug server only when exactly `1`. | `0` (off) |
| `FLASK_ENV` | Set to `production` for a deployment. | Unset during local development |
| `PORT` | Local development server port. | `5050` |

Copy `.env.example` only as a reference for the variable names. This project does not automatically read it. In production, the app refuses to start unless both `SECRET_KEY` and `ADMIN_PASSWORD` are present in the environment. The example WSGI file contains placeholders only; replace them privately before deployment.

## Running tests

```sh
.venv/bin/python -m pytest -v
```

The tests use temporary databases and do not require changing the local scholarship database.

## Deployment on PythonAnywhere

1. Create a PythonAnywhere account and upload or clone this project into your home directory. The expected example path is `/home/yourusername/ScholarCheck`; replace `yourusername` with your account name.
2. In the **Web** tab, create a manual-config web app using Python 3.9 or newer, if that version is offered for your account.
3. Open a Bash console, create a virtual environment using the Python version selected for the web app, and install the project dependencies. For example, replace `3.10` with your selected version:

   ```sh
   python3.10 -m venv ~/.virtualenvs/scholarcheck
   ~/.virtualenvs/scholarcheck/bin/python -m pip install -r ~/ScholarCheck/requirements.txt
   ```

4. In the **Web** tab, set the virtualenv path to `~/.virtualenvs/scholarcheck`.
5. Open the WSGI configuration file shown in the Web tab. Replace its contents with `deploy/pythonanywhere_wsgi.py` from this project, then update:
   - `/home/yourusername/ScholarCheck` to the actual project path.
   - `REPLACE_WITH_A_LONG_RANDOM_SECRET_KEY` with a newly generated private random key.
   - `REPLACE_WITH_A_STRONG_UNIQUE_ADMIN_PASSWORD` with a strong private administrator password.

   Keep both values private; do not commit a modified WSGI file containing real credentials.
6. In the Web tab's **Static files** section, add a mapping from `/static/` to `/home/yourusername/ScholarCheck/app/static/`, using your actual path.
7. Click **Reload** in the Web tab and open the domain shown there. On first startup, ScholarCheck creates the instance directory, initializes SQLite, and inserts the five bundled schemes and their rules.
8. Visit `/admin/login` and sign in as `admin` with the `ADMIN_PASSWORD` value configured in the WSGI file. The password is stored as a hash after initial administrator creation.

Do not enable Flask debug mode on the hosted app. Keep a backup of the SQLite database before making manual database changes. Free-tier account features and available Python versions can change; follow the options currently shown in your PythonAnywhere account.

## Schemes covered

| Scheme | Main rules represented in the app | Official source |
|---|---|---|
| PM-USP Central Sector Scholarship | Class XII percentile above 80; family income at most ₹450,000; regular mode; no other scholarship or fee reimbursement | [Ministry of Education](https://www.education.gov.in/node/21262) |
| AICTE Pragati Scholarship | Female student; no more than two girls in the family availing the scheme; degree/diploma; income below ₹800,000; first year or second year by lateral entry | [AICTE Pragati](https://www.aicte-india.org/schemes/students-development-schemes/Pragati) |
| AICTE Saksham Scholarship | Disability percentage at least 40; degree/diploma; income at most ₹800,000 | [AICTE Saksham guidelines](https://www.aicte-india.org/sites/default/files/Saksham%20Scheme%20Guidelines.pdf) |
| Karnataka SC/ST Post-Matric Scholarship | Karnataka domicile; SC/ST category; degree/diploma/post-matric course; income at most ₹250,000 | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) |
| Karnataka OBC Post-Matric Scholarship | Karnataka domicile; Category 1, 2A, 3A, or 3B; degree/diploma/post-matric course; category-specific income ceiling (Category 1 ₹250,000; 2A/3A/3B ₹100,000) | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) |

These are the rules currently stored in the bundled seed data. Applicants should verify current requirements with the scheme authority.

## Rule verification

The dates below are the `last_verified` values stored with the bundled scheme data. The verifier identity has not been supplied.

| Scheme | Source | Last verified | Verified by |
|---|---|---|---|
| PM-USP Central Sector Scholarship | [Ministry of Education](https://www.education.gov.in/node/21262) | 2026-12-14 | TO BE CONFIRMED |
| AICTE Pragati Scholarship | [AICTE Pragati](https://www.aicte-india.org/schemes/students-development-schemes/Pragati) | 2026-12-14 | TO BE CONFIRMED |
| AICTE Saksham Scholarship | [AICTE Saksham guidelines](https://www.aicte-india.org/sites/default/files/Saksham%20Scheme%20Guidelines.pdf) | 2026-12-14 | TO BE CONFIRMED |
| Karnataka SC/ST Post-Matric Scholarship | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) | 2026-12-14 | TO BE CONFIRMED |
| Karnataka OBC Post-Matric Scholarship | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) | 2026-12-14 | TO BE CONFIRMED |

## Limitations

- Only five schemes are included.
- The interface is English only.
- Survey, usability testing, and compatibility testing are planned Phase-2 work and have not been completed as part of this prototype.
- Rules and scheme details can change; the app's stored dates do not guarantee that an authority's current rules have been independently confirmed.
- The app provides preliminary matches, not applications, awards, or official determinations.

## Disclaimer

This tool gives preliminary guidance only. Final eligibility is decided by the sanctioning authority.
