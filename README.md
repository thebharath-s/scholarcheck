# 🎓 ScholarCheck

<p align="center">
  <strong>Scholarship &amp; Government Scheme Eligibility Checker</strong><br>
  Preliminary eligibility guidance, based on transparent rules and a single student form.
</p>

<p align="center">
  <a href="https://thebharaths.pythonanywhere.com/">🌐 Live demo</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/thebharath-s/scholarcheck">📦 GitHub repository</a>
</p>

<p align="center">
  <strong>Python</strong> · <strong>Flask</strong> · <strong>SQLite</strong> ·
  <strong>HTML/CSS/JavaScript</strong> · <strong>pytest</strong>
</p>

ScholarCheck helps students compare their course and eligibility details with a small set of scholarship and government-scheme rules. It explains which checks passed, failed, or need more information. It is a prototype: it does not submit applications or make official eligibility decisions.

> ⚠️ **Important:** This tool gives preliminary guidance only. Final eligibility is decided by the sanctioning authority.

## ✨ Product tour

The images below are screenshots of the deployed ScholarCheck application.

### 📝 One form for student details

Enter study information and relevant eligibility details once. Student answers are checked for the current request only and are not saved to the database.

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.19.45%E2%80%AFPM.png" alt="ScholarCheck eligibility form with study details" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.20.47%E2%80%AFPM.png" alt="Eligibility form fields and check eligibility button" width="100%">
</p>

### 📊 Clear, rule-based results

Each result includes a status, reasons, benefit information, verification date, and expandable documents and official links.

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.21.00%E2%80%AFPM.png" alt="Eligible scholarship results with rule explanations" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.21.16%E2%80%AFPM.png" alt="Eligible scholarship result cards with benefit and rule details" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.21.29%E2%80%AFPM.png" alt="Not eligible results with passed and failed rule explanations" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.21.37%E2%80%AFPM.png" alt="Additional not eligible scholarship results and rule explanations" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.22.02%E2%80%AFPM.png" alt="Administrator sign-in screen" width="100%">
</p>

### 🛠️ Scheme administration

Administrators can maintain schemes and edit their eligibility rules through the protected admin area.

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.22.16%E2%80%AFPM.png" alt="Administrator scheme maintenance page" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.22.50%E2%80%AFPM.png" alt="Administrator adding a scholarship scheme" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.22.27%E2%80%AFPM.png" alt="Administrator editing scheme details and eligibility rules" width="100%">
</p>

<p align="center">
  <img src="screenshots/Screenshot%202026-12-20%20at%205.23.19%E2%80%AFPM.png" alt="Administrator scheme list with active and inactive statuses" width="100%">
</p>

## 🌟 Features

| | Feature | What it does |
|---|---|---|
| 🎓 | **Single student form** | Collects study, course, category, income, marks, disability, domicile, and related eligibility details in one place. |
| ⚖️ | **Rule engine** | Evaluates stored rules and sorts eligible results using deadline and benefit information. |
| ✅ | **Three result groups** | Separates schemes into **Eligible**, **More information needed**, and **Not eligible**. |
| 🧾 | **Reasons and scheme details** | Shows rule outcomes, benefits, documents, official links, and the last-verified date. |
| 🛡️ | **Protected administration** | Supports scheme and rule management, CSRF protection, hashed admin passwords, and a change log for edits. |
| 🔒 | **Privacy-conscious checks** | Student profile answers are used for that request only; the app does not collect Aadhaar or bank details and does not accept uploads. |

## 🧰 Tech stack

- **Backend:** Python 3.9+, Flask, Flask-WTF, Werkzeug
- **Database:** SQLite
- **Frontend:** HTML, CSS, vanilla JavaScript
- **Tests:** pytest
- **Deployment template:** PythonAnywhere WSGI

The application does not load `.env` files automatically. Set environment variables in your shell or hosting configuration.

## 🗂️ Project structure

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
docs/
  Scholarship_Eligibility_Checker_Report_v2.pdf
screenshots/            Application screenshots used in this README
tests/
  test_database.py
  test_engine.py
  test_profiles.py
  test_routes.py
  test_run.py
  test_validation.py
instance/               Local SQLite database (ignored by Git)
run.py                  Local development server
```

## 🚀 Run locally

### Requirements

- Python 3.9 or newer
- Git

### Setup

From the project directory:

```sh
git clone https://github.com/thebharath-s/scholarcheck.git
cd scholarcheck
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python data/seed.py
.venv/bin/python run.py
```

Open [http://127.0.0.1:5050](http://127.0.0.1:5050). On startup, the application creates its instance directory and initializes/seeds the SQLite database. Ordinary seeding preserves existing schemes and rules. To intentionally replace seeded scheme content and rules:

```sh
.venv/bin/python data/seed.py --force
```

### ⚙️ Environment variables

| Variable | Purpose | Example / behavior |
|---|---|---|
| `SECRET_KEY` | Flask session signing key; required in production. | Use a long, random private value. |
| `ADMIN_PASSWORD` | Initial administrator password; required in production. | Use a strong, unique private value. |
| `FLASK_DEBUG` | Enables the local debug server only when exactly `1`. | `0` (off) |
| `FLASK_ENV` | Selects production startup checks when set to `production`. | Unset for local development |
| `PORT` | Local development server port. | `5050` |

The `.env.example` file documents variable names with placeholders; it is not loaded by the application. In production, the app refuses to start unless both `SECRET_KEY` and `ADMIN_PASSWORD` are set in the environment. The WSGI template also contains placeholders only: configure real values privately on the host and never commit them.

## 🧪 Run tests

```sh
.venv/bin/python -m pytest -v
```

The tests use temporary databases and do not require changing the local scholarship database.

## ☁️ Deploy on PythonAnywhere

> 🖥️ **Run these commands in PythonAnywhere's browser-based Bash console**, opened from the PythonAnywhere Dashboard with the **$ Bash** button. Do not run them in your local Mac/Linux terminal. A server prompt should look like `12:34 ~ $`.

The paths below are for the account `thebharaths`. If you deploy under a different username, replace `/home/thebharaths` with your own home directory everywhere.

### 1. 🔐 Generate deployment credentials

In the PythonAnywhere Bash console, generate a random 64-character hexadecimal secret key:

```sh
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output somewhere private so you can paste it into the WSGI configuration. Also choose a strong, unique administrator password that you do not use for another account.

> 🔒 Never paste real credentials into this README, commit them to Git, or share them in screenshots. The WSGI file on the server is private configuration.

### 2. 📥 Clone the project and check Python

In the same PythonAnywhere Bash console:

```sh
git clone https://github.com/thebharath-s/scholarcheck.git ScholarCheck
ls ~/ScholarCheck
ls /usr/bin/python3*
```

Choose the highest Python version available that is **3.10 or newer**. For the steps below, the example uses Python 3.11. If `python3.11` is unavailable, substitute the executable for a supported version listed by the last command. The project dependencies support Python 3.9 and newer.

### 3. 🧪 Create the virtual environment and test

Replace `python3.11` with the version you selected:

```sh
python3.11 -m venv ~/.virtualenvs/scholarcheck
~/.virtualenvs/scholarcheck/bin/python -m pip install -r ~/ScholarCheck/requirements.txt
~/.virtualenvs/scholarcheck/bin/python -c "import flask, flask_wtf; print('Flask OK', flask.__version__)"
cd ~/ScholarCheck
~/.virtualenvs/scholarcheck/bin/python -m pytest -q
```

The project test suite should pass before configuring the hosted web app.

### 4. 🌐 Create the PythonAnywhere web app

1. Open the **Web** tab and click **Add a new web app**.
2. Confirm the displayed domain, for example `thebharaths.pythonanywhere.com`, then click **Next**.
3. Select **Manual configuration** (not Flask), choose **Python 3.11** if available, then click **Next**. If Python 3.11 is unavailable, use an available version supported by the account and project.
4. On the web app configuration page, set:
   - **Source code:** `/home/thebharaths/ScholarCheck`
   - **Virtualenv:** `/home/thebharaths/.virtualenvs/scholarcheck`

### 5. 🧩 Configure the WSGI file

1. On the web app configuration page, open the **WSGI configuration file** link. Its path will be similar to `/var/www/thebharaths_pythonanywhere_com_wsgi.py`.
2. Replace the file contents with the template below.
3. Substitute the secret-key placeholder with the generated key and the admin-password placeholder with your chosen password. Keep the quotation marks, and do not share or commit the completed file.
4. Save the WSGI file.

```python
import os
import sys

path = "/home/thebharaths/ScholarCheck"
if path not in sys.path:
    sys.path.insert(0, path)

os.environ["SECRET_KEY"] = "PASTE_YOUR_64_CHARACTER_KEY_HERE"
os.environ["ADMIN_PASSWORD"] = "PASTE_YOUR_STRONG_ADMIN_PASSWORD_HERE"
os.environ["FLASK_ENV"] = "production"

from app import create_app

application = create_app()
```

This follows the application's factory interface and enables production startup checks. The real key and password belong only in the server-side WSGI configuration.

### 6. 🎨 Map static files

In the **Static files** section, add this mapping:

| URL | Directory |
|---|---|
| `/static/` | `/home/thebharaths/ScholarCheck/app/static/` |

### 7. 🔒 Enable HTTPS and reload

1. In the **Security** section, switch **Force HTTPS** on.
2. Return to the top of the **Web** tab and click **Reload thebharaths.pythonanywhere.com** (use the domain shown for your account).
3. Open `https://thebharaths.pythonanywhere.com`. On first startup, ScholarCheck creates the instance directory, initializes SQLite, and seeds the five bundled schemes and their rules.
4. Visit `/admin/login` and sign in with username `admin` and the `ADMIN_PASSWORD` configured in the WSGI file. The initial admin password is stored as a hash.

Do not enable Flask debug mode on the hosted app. Back up the SQLite database before making manual database changes. PythonAnywhere free-tier features and available Python versions can change; follow the current options shown in your account.

## 🎯 Schemes covered

| Scheme | Main rules represented in the app | Official source |
|---|---|---|
| PM-USP Central Sector Scholarship | Class XII percentile above 80; family income at most ₹450,000; regular mode; no other scholarship or fee reimbursement | [Ministry of Education](https://www.education.gov.in/node/21262) |
| AICTE Pragati Scholarship | Female student; no more than two girls in the family availing the scheme; degree/diploma; income below ₹800,000; first year or second year by lateral entry | [AICTE Pragati](https://www.aicte-india.org/schemes/students-development-schemes/Pragati) |
| AICTE Saksham Scholarship | Disability percentage at least 40; degree/diploma; income at most ₹800,000 | [AICTE Saksham guidelines](https://www.aicte-india.org/sites/default/files/Saksham%20Scheme%20Guidelines.pdf) |
| Karnataka SC/ST Post-Matric Scholarship | Karnataka domicile; SC/ST category; degree/diploma/post-matric course; income at most ₹250,000 | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) |
| Karnataka OBC Post-Matric Scholarship | Karnataka domicile; Category 1, 2A, 3A, or 3B; degree/diploma/post-matric course; category-specific income ceiling (Category 1 ₹250,000; 2A/3A/3B ₹100,000) | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) |

These are the rules currently stored in the bundled seed data. Applicants should verify current requirements with the scheme authority.

## 🔎 Rule verification

The dates below are the `last_verified` values stored with the bundled scheme data. The verifier identity has not been supplied.

| Scheme | Source | Last verified | Verified by |
|---|---|---|---|
| PM-USP Central Sector Scholarship | [Ministry of Education](https://www.education.gov.in/node/21262) | 2026-12-14 | TO BE CONFIRMED |
| AICTE Pragati Scholarship | [AICTE Pragati](https://www.aicte-india.org/schemes/students-development-schemes/Pragati) | 2026-12-14 | TO BE CONFIRMED |
| AICTE Saksham Scholarship | [AICTE Saksham guidelines](https://www.aicte-india.org/sites/default/files/Saksham%20Scheme%20Guidelines.pdf) | 2026-12-14 | TO BE CONFIRMED |
| Karnataka SC/ST Post-Matric Scholarship | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) | 2026-12-14 | TO BE CONFIRMED |
| Karnataka OBC Post-Matric Scholarship | [Karnataka State Scholarship Portal](https://ssp.karnataka.gov.in) | 2026-12-14 | TO BE CONFIRMED |

## ⚠️ Limitations

- Only five schemes are included.
- The interface is English only.
- Survey, usability testing, and compatibility testing are planned Phase-2 work and have not been completed as part of this prototype.
- Scheme rules and details can change; stored verification dates do not guarantee that current requirements have been independently confirmed.
- The app provides preliminary matches, not applications, awards, or official determinations.

## 📣 Disclaimer

> This tool gives preliminary guidance only. Final eligibility is decided by the sanctioning authority.
