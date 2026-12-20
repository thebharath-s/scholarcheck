import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "features.db"),
        "ADMIN_PASSWORD": "test-password",
    })
    return app.test_client()


def login(client):
    return client.post("/admin/login", data={"username": "admin", "password": "test-password"})


def test_survey_submission(client):
    response = client.post("/survey", data={
        "learn_source": "College notice board",
        "missed_deadline": "No",
        "confusing_field": "income",
        "device": "Smartphone",
        "preferred_language": "Both",
        "preferred_features": "reminders",
        "usability_rating": "5",
    })
    assert response.status_code == 302


def test_language_toggle(client):
    response = client.get("/language/kn", follow_redirects=False)
    assert response.status_code == 302


def test_admin_can_edit_rule(client):
    login(client)
    response = client.post("/admin/rule/1", data={
        "field": "family_income",
        "operator": "lte",
        "value": "450000",
        "description": "Annual family income must not exceed ₹4.5 lakh",
    })
    assert response.status_code == 302


def test_calendar_download(client):
    response = client.get("/scheme/1/calendar")
    assert response.status_code == 200
    assert response.mimetype == "text/calendar"
    assert b"BEGIN:VCALENDAR" in response.data
