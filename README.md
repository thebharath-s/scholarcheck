# ScholarCheck

A Flask-based Scholarship and Government Scheme Eligibility Checker based on the project report.

## Structure

- `app/` contains Flask setup, routes, rule engine, validation, authentication, templates, and static assets.
- `data/schema.sql` defines the SQLite schema.
- `data/schemes_seed.json` contains the five report schemes and rules.
- `data/seed.py` loads the JSON seed data.
- `tests/` contains engine, route, database, and Table 4.5 profile tests.
- `docs/` contains the project report.

## Setup

```sh
cd /Users/prithish/ScholarCheck
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

Open `http://127.0.0.1:5050` if port 5000 is occupied by macOS AirPlay. You can change the port in `run.py`.

## Seed Database

```sh
.venv/bin/python data/seed.py
```

## Test

```sh
.venv/bin/python -m pytest
```

## Administrator

Open `/admin/login`. The development credentials are `admin` / `admin123`; set `ADMIN_PASSWORD` before deployment. Passwords are stored with PBKDF2 hashes.

The SQLite database is in `instance/scholarcheck.db`. Student profiles are processed only for the current check and are not stored.
