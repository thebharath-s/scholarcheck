import re

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db"),
        "ADMIN_PASSWORD": "test-password",
    })
    return app.test_client()


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Find schemes" in response.data


def test_missing_profile_fields_return_form(client):
    response = client.post("/check", data={})
    assert response.status_code == 200
    assert b"Please complete this field" in response.data


def test_admin_can_add_scheme(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})
    response = client.post("/admin/scheme", data={
        "name": "Test Scheme",
        "provider": "Test Provider",
        "benefit": "Test benefit",
        "documents": "Test documents",
        "application_link": "https://example.com/apply",
        "source_link": "https://example.com/source",
        "last_verified": "2026-12-20",
        "deadline": "2027-03-31",
        "exclusive_group": "test_awards",
    })
    assert response.status_code == 302
    with client.application.app_context():
        from app.database import get_db
        db = get_db()
        scheme = db.execute(
            "SELECT exclusive_group FROM schemes WHERE name = 'Test Scheme'"
        ).fetchone()
        assert scheme["exclusive_group"] == "test_awards"


def test_admin_can_add_and_delete_rule_with_audit_log(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})

    scheme_id = 1
    edit_page = client.get(f"/admin/scheme/{scheme_id}")
    assert b"Add rule" in edit_page.data
    assert b"Delete rule" in edit_page.data

    response = client.post(f"/admin/scheme/{scheme_id}/rule", data={
        "field": "course_discipline",
        "operator": "eq",
        "value": "engineering",
        "description": "Student course discipline must be engineering",
    })
    assert response.status_code == 302
    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        rule = db.execute("""
            SELECT * FROM rules
            WHERE scheme_id = ? AND field = 'course_discipline'
        """, (scheme_id,)).fetchone()
        add_audit = db.execute(
            "SELECT * FROM change_log WHERE rule_id = ?", (rule["id"],)
        ).fetchone()
        assert add_audit["old_value"] == ""
        assert "field=course_discipline;operator=eq;value=engineering" in add_audit["new_value"]
        rule_id = rule["id"]

    response = client.post(f"/admin/rule/{rule_id}/delete")
    assert response.status_code == 302
    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM rules WHERE id = ?", (rule_id,)).fetchone()[0] == 0
        delete_audit = db.execute(
            "SELECT * FROM change_log WHERE scheme_id = ? AND new_value = 'Rule deleted'",
            (scheme_id,),
        ).fetchone()
        assert f"field=course_discipline;operator=eq;value=engineering" in delete_audit["old_value"]


def test_admin_rule_add_validates_input_before_writing(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})
    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        before = db.execute("SELECT COUNT(*) FROM rules WHERE scheme_id = 1").fetchone()[0]

    response = client.post("/admin/scheme/1/rule", data={
        "field": "family_income",
        "operator": "lte",
        "value": "nan",
        "description": "Invalid income rule",
    })
    assert response.status_code == 302
    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM rules WHERE scheme_id = 1").fetchone()[0] == before


def test_admin_edit_rule_rejects_invalid_operator_without_logging(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})

    response = client.post("/admin/rule/1", data={
        "field": "family_income",
        "operator": "invalid",
        "value": "450000",
        "description": "Invalid rule",
    })
    assert response.status_code == 302

    with client.application.app_context():
        from app.database import get_db
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM change_log").fetchone()[0] == 0
        assert db.execute("SELECT operator FROM rules WHERE id = 1").fetchone()["operator"] != "invalid"


def test_admin_can_edit_category_income_rule_and_audit_change(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})

    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        rule = db.execute("""
            SELECT rules.id, schemes.id AS scheme_id
            FROM rules JOIN schemes ON schemes.id = rules.scheme_id
            WHERE schemes.name = 'Karnataka OBC Post-Matric Scholarship'
              AND rules.field = 'category_income'
        """).fetchone()

    edit_page = client.get(f"/admin/scheme/{rule['scheme_id']}")
    assert b'value="category_income"' in edit_page.data

    response = client.post(f"/admin/rule/{rule['id']}", data={
        "field": "category_income",
        "operator": "category_lte",
        "value": "1:300000,2A:150000,3A:100000,3B:100000",
        "description": "Updated category income limit",
    })
    assert response.status_code == 302

    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        updated_rule = db.execute(
            "SELECT * FROM rules WHERE id = ?", (rule["id"],)
        ).fetchone()
        audit = db.execute(
            "SELECT * FROM change_log WHERE rule_id = ?", (rule["id"],)
        ).fetchone()
        assert updated_rule["value"] == "1:300000,2A:150000,3A:100000,3B:100000"
        assert audit["old_value"].startswith("field=category_income;")
        assert audit["new_value"].endswith("description=Updated category income limit")


def test_admin_rejects_malformed_category_income_rule(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})

    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        rule = db.execute("""
            SELECT rules.id, rules.value
            FROM rules JOIN schemes ON schemes.id = rules.scheme_id
            WHERE schemes.name = 'Karnataka OBC Post-Matric Scholarship'
              AND rules.field = 'category_income'
        """).fetchone()
        original_value = rule["value"]

    response = client.post(f"/admin/rule/{rule['id']}", data={
        "field": "category_income",
        "operator": "category_lte",
        "value": "1:not-a-number",
        "description": "Malformed category income limit",
    })
    assert response.status_code == 302

    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        assert db.execute(
            "SELECT value FROM rules WHERE id = ?", (rule["id"],)
        ).fetchone()["value"] == original_value
        assert db.execute(
            "SELECT COUNT(*) FROM change_log WHERE rule_id = ?", (rule["id"],)
        ).fetchone()[0] == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("application_link", "not-a-url"),
        ("last_verified", "20-12-2026"),
        ("deadline", "tomorrow"),
    ],
)
def test_admin_rejects_invalid_scheme_fields(client, field, value):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})
    scheme = {
        "name": "Invalid Scheme",
        "provider": "Test Provider",
        "benefit": "Test benefit",
        "documents": "Test documents",
        "application_link": "https://example.com/apply",
        "source_link": "https://example.com/source",
        "last_verified": "2026-12-20",
        "deadline": "",
    }
    scheme[field] = value
    response = client.post("/admin/scheme", data=scheme)

    assert response.status_code == 302
    with client.application.app_context():
        from app.database import get_db

        db = get_db()
        assert db.execute(
            "SELECT COUNT(*) FROM schemes WHERE name = 'Invalid Scheme'"
        ).fetchone()[0] == 0


def test_admin_edit_scheme_logs_change(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})
    response = client.post("/admin/scheme/1", data={
        "name": "PM-USP Central Sector Scholarship",
        "provider": "Ministry of Education",
        "benefit": "Updated benefit",
        "documents": "Income certificate",
        "application_link": "https://scholarships.gov.in",
        "source_link": "https://www.education.gov.in/node/21262",
        "last_verified": "2026-12-20",
        "deadline": "2027-03-31",
        "exclusive_group": "central_aicte_awards",
    })
    assert response.status_code == 302
    with client.application.app_context():
        from app.database import get_db
        db = get_db()
        scheme = db.execute("SELECT benefit FROM schemes WHERE id = 1").fetchone()
        change = db.execute("SELECT * FROM change_log WHERE scheme_id = 1").fetchone()
        assert scheme["benefit"] == "Updated benefit"
        assert "benefit=₹12,000 per year" in change["old_value"]
        assert "benefit=Updated benefit" in change["new_value"]


def test_admin_numeric_rule_rejects_non_numeric_value(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})
    response = client.post("/admin/rule/1", data={
        "field": "family_income",
        "operator": "lte",
        "value": "not-a-number",
        "description": "Income limit",
    })
    assert response.status_code == 302


def test_admin_add_scheme_requires_fields(client):
    client.post("/admin/login", data={"username": "admin", "password": "test-password"})
    response = client.post("/admin/scheme", data={"name": "Incomplete"})
    assert response.status_code == 302
    with client.application.app_context():
        from app.database import get_db
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM schemes WHERE name = 'Incomplete'").fetchone()[0] == 0


def test_results_show_mutually_exclusive_warning(client):
    response = client.post("/check", data={
        "course_level": "degree",
        "course_discipline": "engineering",
        "course_mode": "regular",
        "admission_year": "first",
        "gender": "female",
        "category": "2A",
        "family_income": "300000",
        "percentile_12": "85",
        "disability": "45",
        "has_disability": "yes",
        "domicile": "karnataka",
        "girls_in_family": "0",
        "other_scholarship": "no",
    })
    assert response.status_code == 200
    assert b"Mutually exclusive schemes" in response.data
    assert b"PM-USP Central Sector Scholarship" in response.data
    assert b"AICTE Saksham Scholarship" in response.data
    assert b"<h2>Eligible" in response.data
    assert b"<h2>More information needed" in response.data
    assert b"<h2>Not eligible" in response.data


def test_post_without_csrf_is_rejected():
    import tempfile

    from app import create_app

    with tempfile.TemporaryDirectory() as directory:
        app = create_app({
            "TESTING": False,
            "WTF_CSRF_ENABLED": True,
            "DATABASE": directory + "/csrf.db",
        })
        csrf_client = app.test_client()
        response = csrf_client.post("/check", data={})
        assert response.status_code == 400
        assert csrf_client.post("/admin/scheme/1/rule", data={}).status_code == 400
        assert csrf_client.post("/admin/rule/1/delete", data={}).status_code == 400


def test_valid_profile_returns_results(client):
    response = client.post("/check", data={
        "course_level": "degree",
        "course_discipline": "engineering",
        "course_mode": "regular",
        "admission_year": "first",
        "gender": "female",
        "category": "2A",
        "family_income": "300000",
        "percentile_12": "85",
        "has_disability": "no",
        "disability": "",
        "domicile": "karnataka",
        "girls_in_family": "0",
        "other_scholarship": "no",
    })
    assert response.status_code == 200
    assert b"Eligibility report" in response.data


def test_no_disability_is_collected_as_zero():
    from app.routes import collect_profile

    profile = collect_profile({
        "has_disability": "no",
        "course_discipline": "engineering",
    })
    assert profile["has_disability"] == "no"
    assert profile["disability"] == "0"
    assert profile["course_discipline"] == "engineering"


def test_disability_percentage_field_starts_hidden_and_toggles_in_javascript(client):
    response = client.get("/")
    assert b'<div data-disability-field hidden>' in response.data
    javascript = (
        client.get("/static/js/main.js").get_data(as_text=True)
    )
    assert 'disabilitySelect.value === "yes"' in javascript
    assert "disabilityField.hidden = !hasDisability;" in javascript


def test_main_javascript_contains_numeric_range_and_blur_validation(client):
    javascript = client.get("/static/js/main.js").get_data(as_text=True)

    assert 'family_income: {' in javascript
    assert 'isValid: (value) => value >= 0' in javascript
    assert 'percentile_12: {' in javascript
    assert 'value >= 0 && value <= 100' in javascript
    assert 'disability: {' in javascript
    assert 'isEnabled: () => !disabilitySelect || disabilitySelect.value === "yes"' in javascript
    assert 'girls_in_family: {' in javascript
    assert 'Number.isInteger(value) && value >= 0' in javascript
    assert 'field.addEventListener("blur"' in javascript
    assert 'Enter a number between 0 and 100' in javascript
    assert 'field.setAttribute("aria-invalid", "true")' in javascript
    assert 'field.insertAdjacentElement("afterend", error)' in javascript
    assert 'form.querySelector(\'[aria-invalid="true"]\')' in javascript


def test_no_disability_answer_makes_saksham_not_eligible(client):
    response = client.post("/check", data={
        "course_level": "degree",
        "course_discipline": "engineering",
        "course_mode": "regular",
        "admission_year": "first",
        "gender": "male",
        "category": "general",
        "family_income": "600000",
        "percentile_12": "60",
        "has_disability": "no",
        "domicile": "karnataka",
        "girls_in_family": "0",
        "other_scholarship": "no",
    })
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    saksham_card = re.search(
        r'<article class="result-card not-eligible">.*?'
        r"<h2>AICTE Saksham Scholarship</h2>.*?</article>",
        html,
        flags=re.DOTALL,
    )
    assert saksham_card
