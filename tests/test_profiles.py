import pytest

from app.engine import evaluate_profile


def load_seeded_results(profile, test_app):
    from app.database import get_db

    with test_app.app_context():
        db = get_db()
        schemes = db.execute("SELECT * FROM schemes WHERE active = 1").fetchall()
        rules = {}
        for scheme in schemes:
            rules[scheme["id"]] = db.execute(
                "SELECT * FROM rules WHERE scheme_id = ?", (scheme["id"],)
            ).fetchall()
        return {result["scheme"]["name"]: result["status"]
                for result in evaluate_profile(profile, schemes, rules)}


@pytest.fixture
def test_app(tmp_path):
    from app import create_app

    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "profiles.db"),
    })
    return app


def test_profile_one_pragati_and_central_eligible(test_app):
    profile = {
        "gender": "female", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "300000", "percentile_12": "85",
        "category": "2A", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "2",
    }
    results = load_seeded_results(profile, test_app)
    assert results["AICTE Pragati Scholarship"] == "eligible"
    assert results["PM-USP Central Sector Scholarship"] == "eligible"
    assert results["Karnataka OBC Post-Matric Scholarship"] == "not eligible"


def test_profile_two_sc_scheme_eligible(test_app):
    profile = {
        "gender": "male", "course_level": "post_matric", "course_mode": "regular",
        "admission_year": "first", "family_income": "200000", "percentile_12": "60",
        "category": "SC", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "0",
    }
    results = load_seeded_results(profile, test_app)
    assert results["Karnataka SC/ST Post-Matric Scholarship"] == "eligible"
    assert results["PM-USP Central Sector Scholarship"] == "not eligible"


def test_profile_three_saksham_eligible(test_app):
    profile = {
        "gender": "male", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "600000", "percentile_12": "60",
        "category": "general", "domicile": "karnataka", "disability": "45",
        "other_scholarship": "no", "girls_in_family": "0",
    }
    results = load_seeded_results(profile, test_app)
    assert results["AICTE Saksham Scholarship"] == "eligible"


def test_karnataka_course_rules_accept_degree(test_app):
    profile = {
        "gender": "male", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "200000", "percentile_12": "60",
        "category": "SC", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "0",
    }
    results = load_seeded_results(profile, test_app)
    assert results["Karnataka SC/ST Post-Matric Scholarship"] == "eligible"


def test_category_2a_income_200000_is_not_eligible(test_app):
    profile = {
        "gender": "female", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "200000", "percentile_12": "60",
        "category": "2A", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "0",
    }
    results = load_seeded_results(profile, test_app)
    assert results["Karnataka OBC Post-Matric Scholarship"] == "not eligible"


def test_category_1_income_250000_is_eligible(test_app):
    profile = {
        "gender": "male", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "250000", "percentile_12": "60",
        "category": "1", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "0",
    }
    results = load_seeded_results(profile, test_app)
    assert results["Karnataka OBC Post-Matric Scholarship"] == "eligible"


def test_pragati_rejects_more_than_two_girls(test_app):
    profile = {
        "gender": "female", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "300000", "percentile_12": "85",
        "category": "2A", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "3",
    }
    results = load_seeded_results(profile, test_app)
    assert results["AICTE Pragati Scholarship"] == "not eligible"


def test_pragati_accepts_two_girls_including_student(test_app):
    profile = {
        "gender": "female", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "300000", "percentile_12": "85",
        "category": "2A", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "2",
    }
    results = load_seeded_results(profile, test_app)
    assert results["AICTE Pragati Scholarship"] == "eligible"


def test_mutually_exclusive_eligible_group_is_reported(test_app):
    profile = {
        "gender": "female", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "300000", "percentile_12": "85",
        "category": "2A", "domicile": "karnataka", "disability": "45",
        "other_scholarship": "no", "girls_in_family": "0",
    }
    results = load_seeded_results(profile, test_app)
    assert results["PM-USP Central Sector Scholarship"] == "eligible"
    assert results["AICTE Pragati Scholarship"] == "eligible"


def test_profile_four_missing_income_is_not_rejection(test_app):
    profile = {
        "gender": "female", "course_level": "degree", "course_mode": "regular",
        "admission_year": "first", "family_income": "", "percentile_12": "85",
        "category": "general", "domicile": "karnataka", "disability": "0",
        "other_scholarship": "no", "girls_in_family": "0",
    }
    results = load_seeded_results(profile, test_app)
    assert results["AICTE Pragati Scholarship"] == "more information needed"
