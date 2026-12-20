# ScholarCheck

A Flask-based Scholarship and Government Scheme Eligibility Checker based on the project report.

## Features

- Mobile-first eligibility form and criterion-wise results
- SQLite rule database with five seeded schemes
- Administrator editing for scheme metadata and rules
- Scheme activation and deactivation
- Official source links and last-verified dates
- pytest unit and route testing

## Setup

```sh
cd /Users/prithish/ScholarCheck
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

Open `http://127.0.0.1:5000`.

## Test

```sh
.venv/bin/python -m pytest
```

## Administrator

Open `/admin/login`. The development credentials are `admin` / `admin123`; set `ADMIN_PASSWORD` before deployment.

The prototype stores its SQLite database in `instance/scholarcheck.db`. Student profile entries are processed for the current request and are not saved.
