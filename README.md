# ScholarCheck

A Flask-based Scholarship and Government Scheme Eligibility Checker based on the project report.

## Features

- Mobile-first eligibility form and criterion-wise results
- SQLite rule database with five seeded schemes
- Administrator editing for scheme metadata and rules
- Rule and 2026–27 verification audit history
- Student usability survey
- Kannada/English interface switch
- Deadline `.ics` reminders and printable document checklists
- CSRF protection and production security headers
- pytest suite and GitHub Actions CI
- Gunicorn, Docker, and Render deployment configuration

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
