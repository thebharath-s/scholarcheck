import sqlite3
from flask import g, current_app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    app.teardown_appcontext(close_db)

    with app.app_context():
        db = get_db()
        db.executescript("""
            CREATE TABLE IF NOT EXISTS schemes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                provider TEXT NOT NULL,
                benefit TEXT NOT NULL,
                documents TEXT NOT NULL,
                application_link TEXT NOT NULL,
                source_link TEXT NOT NULL,
                last_verified TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                deadline TEXT
            );

            CREATE TABLE IF NOT EXISTS rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scheme_id INTEGER NOT NULL,
                field TEXT NOT NULL,
                operator TEXT NOT NULL,
                value TEXT NOT NULL,
                description TEXT NOT NULL,
                FOREIGN KEY (scheme_id) REFERENCES schemes(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            );
        """)

        db.commit()
        seed_database(db)


def seed_database(db):
    if db.execute("SELECT COUNT(*) FROM schemes").fetchone()[0] > 0:
        return

    schemes = [
        ("PM-USP Central Sector Scholarship", "Ministry of Education", "₹12,000 per year for first three years; ₹20,000 in year four and five", "Income certificate, Class XII marks, bank details, Aadhaar, admission proof", "https://scholarships.gov.in", "https://www.education.gov.in/node/21262", "2026-12-14", "2027-03-31"),
        ("AICTE Pragati Scholarship", "AICTE", "₹50,000 per year", "Income certificate, Aadhaar, admission proof, caste/category certificate if applicable", "https://scholarships.gov.in", "https://www.aicte-india.org/schemes/students-development-schemes/Pragati", "2026-12-14", "2027-04-30"),
        ("AICTE Saksham Scholarship", "AICTE", "₹50,000 per year", "Disability certificate, income certificate, Aadhaar, admission proof", "https://scholarships.gov.in", "https://www.aicte-india.org/schemes/students-development-schemes/Saksham", "2026-12-14", "2027-04-30"),
        ("Karnataka SC/ST Post-Matric Scholarship", "Government of Karnataka", "As per department rules", "Caste certificate, income certificate, domicile certificate, bank details, admission proof", "https://ssp.karnataka.gov.in", "https://ssp.karnataka.gov.in", "2026-12-14", "2027-03-31"),
        ("Karnataka OBC Post-Matric Scholarship", "Government of Karnataka", "As per department rules", "Category certificate, income certificate, domicile certificate, bank details, admission proof", "https://ssp.karnataka.gov.in", "https://ssp.karnataka.gov.in", "2026-12-14", "2027-03-31"),
    ]

    for scheme in schemes:
        cursor = db.execute("""
            INSERT INTO schemes (name, provider, benefit, documents,
                                 application_link, source_link, last_verified, deadline)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (scheme[0], scheme[1], scheme[2], scheme[3], scheme[4], scheme[5], scheme[6], scheme[7]))
        scheme_id = cursor.lastrowid

        if scheme_id == 1:
            rules = [
                ("percentile_12", "gt", "80", "Class XII percentile must be above 80"),
                ("family_income", "lte", "450000", "Annual family income must not exceed ₹4.5 lakh"),
                ("course_mode", "eq", "regular", "Course must be in regular mode"),
                ("other_scholarship", "eq", "no", "No other scholarship or fee reimbursement"),
            ]
        elif scheme_id == 2:
            rules = [
                ("gender", "eq", "female", "Student must be female"),
                ("course_level", "in", "degree,diploma", "Course must be a degree or diploma approved by AICTE"),
                ("family_income", "lt", "800000", "Annual family income must be below ₹8 lakh"),
                ("admission_year", "in", "first,second_lateral", "Applicable to first year or second year by lateral entry"),
            ]
        elif scheme_id == 3:
            rules = [
                ("disability", "gte", "40", "Disability percentage must be at least 40%"),
                ("course_level", "in", "degree,diploma", "Course must be a degree or diploma approved by AICTE"),
                ("family_income", "lte", "800000", "Annual family income must not exceed ₹8 lakh"),
            ]
        elif scheme_id == 4:
            rules = [
                ("domicile", "eq", "karnataka", "Student must have Karnataka domicile"),
                ("category", "in", "SC,ST", "Social category must be SC or ST"),
                ("course_level", "eq", "post_matric", "Course must be post-matric"),
                ("family_income", "lte", "250000", "Annual family income must not exceed ₹2.5 lakh"),
            ]
        else:
            rules = [
                ("domicile", "eq", "karnataka", "Student must have Karnataka domicile"),
                ("category", "in", "1,2A,3A,3B", "Social category must be Karnataka OBC Category 1, 2A, 3A or 3B"),
                ("course_level", "eq", "post_matric", "Course must be post-matric"),
                ("family_income", "lte", "250000", "Annual family income must meet the category limit"),
            ]

        db.executemany("""
            INSERT INTO rules (scheme_id, field, operator, value, description)
            VALUES (?, ?, ?, ?, ?)
        """, [(scheme_id, *rule) for rule in rules])

    db.commit()
