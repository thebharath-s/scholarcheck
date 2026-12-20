from app.engine import evaluate_profile, evaluate_rule


def test_numeric_boundary_passes_at_limit():
    rule = {"field": "family_income", "operator": "lte", "value": "450000", "description": "Income limit"}
    assert evaluate_rule({"family_income": "450000"}, rule) == "pass"


def test_missing_required_value_is_unknown():
    rule = {"field": "percentile_12", "operator": "gt", "value": "80", "description": "Percentile"}
    assert evaluate_rule({"percentile_12": ""}, rule) == "unknown"


def test_profile_is_sorted_by_status():
    scheme = {"id": 1, "name": "Test Scheme", "active": 1, "last_verified": "2026-12-14"}
    rule = {"field": "family_income", "operator": "lte", "value": "450000", "description": "Income limit"}
    results = evaluate_profile({"family_income": "500000"}, [scheme], {1: [rule]})
    assert results[0]["status"] == "not eligible"


def test_membership_boundary_passes():
    rule = {"field": "category", "operator": "in", "value": "SC,ST", "description": "Category"}
    assert evaluate_rule({"category": "st"}, rule) == "pass"


def test_missing_rule_is_more_information_needed():
    scheme = {"id": 1, "name": "Test Scheme", "active": 1, "last_verified": "2026-12-14"}
    rule = {"field": "percentile_12", "operator": "gt", "value": "80", "description": "Percentile"}
    results = evaluate_profile({}, [scheme], {1: [rule]})
    assert results[0]["status"] == "more information needed"
