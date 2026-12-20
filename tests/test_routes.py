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


def test_valid_profile_returns_results(client):
    response = client.post("/check", data={
        "course_level": "degree",
        "course_mode": "regular",
        "admission_year": "first",
        "gender": "female",
        "category": "2A",
        "family_income": "300000",
        "percentile_12": "85",
        "disability": "0",
        "domicile": "karnataka",
        "girls_in_family": "0",
        "other_scholarship": "no",
    })
    assert response.status_code == 200
    assert b"Eligibility report" in response.data
