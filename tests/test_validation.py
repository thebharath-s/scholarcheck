import pytest

from app.validation import validate_profile


@pytest.fixture
def valid_profile():
    return {
        "category": "2A",
        "course_level": "degree",
        "course_discipline": "engineering",
        "course_mode": "regular",
        "admission_year": "first",
        "gender": "female",
        "domicile": "karnataka",
        "other_scholarship": "no",
        "has_disability": "no",
        "family_income": "100000",
        "percentile_12": "85",
        "disability": "0",
        "girls_in_family": "2",
    }


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("category", "unknown"),
        ("course_level", "unknown"),
        ("course_discipline", "arts"),
        ("course_mode", "online"),
        ("admission_year", "fifth"),
        ("gender", "unknown"),
        ("domicile", "unknown"),
        ("other_scholarship", "maybe"),
        ("has_disability", "maybe"),
    ],
)
def test_rejects_categorical_values_not_in_allowed_choices(valid_profile, field, value):
    valid_profile[field] = value
    assert field in validate_profile(valid_profile)


@pytest.mark.parametrize("value", ["nan", "inf", "-inf"])
def test_rejects_non_finite_numeric_values(valid_profile, value):
    valid_profile["family_income"] = value
    assert "family_income" in validate_profile(valid_profile)


def test_disability_percentage_is_required_when_student_has_disability(valid_profile):
    valid_profile["has_disability"] = "yes"
    valid_profile["disability"] = ""
    assert "disability" in validate_profile(valid_profile)


def test_accepts_valid_profile(valid_profile):
    assert validate_profile(valid_profile) == {}
