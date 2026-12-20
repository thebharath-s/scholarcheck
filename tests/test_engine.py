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


def test_eligible_sort_order_deadline_then_benefit():
    later = {"id": 1, "name": "Later", "deadline": "2027-04-30", "benefit": "₹80,000 per year", "active": 1, "last_verified": "2026-12-20"}
    earlier_small = {"id": 2, "name": "Earlier Zeta Small", "deadline": "2027-03-31", "benefit": "₹12,000 per year", "active": 1, "last_verified": "2026-12-20"}
    earlier_large = {"id": 3, "name": "Earlier Alpha Large", "deadline": "2027-03-31", "benefit": "Rs. 50,000 per year", "active": 1, "last_verified": "2026-12-20"}
    no_deadline = {"id": 4, "name": "No Deadline", "deadline": None, "benefit": "₹100,000 per year", "active": 1, "last_verified": "2026-12-20"}

    from app.engine import sort_results
    sorted_results = sort_results([
        {"scheme": later, "status": "eligible", "passed": [], "failed": [], "unknown": []},
        {"scheme": earlier_small, "status": "eligible", "passed": [], "failed": [], "unknown": []},
        {"scheme": earlier_large, "status": "eligible", "passed": [], "failed": [], "unknown": []},
        {"scheme": no_deadline, "status": "eligible", "passed": [], "failed": [], "unknown": []},
    ])
    assert [item["scheme"]["name"] for item in sorted_results] == [
        "Earlier Alpha Large", "Earlier Zeta Small", "Later", "No Deadline"
    ]


def test_category_income_limit_uses_student_category():
    rule = {
        "field": "category_income",
        "operator": "category_lte",
        "value": "1:250000,2A:100000,3A:100000,3B:100000",
        "description": "Category income limit",
    }
    assert evaluate_rule({"category": "2A", "family_income": "200000"}, rule) == "fail"
    assert evaluate_rule({"category": "1", "family_income": "250000"}, rule) == "pass"


def test_category_income_limit_returns_unknown_for_missing_or_invalid_income():
    rule = {
        "field": "category_income",
        "operator": "category_lte",
        "value": "1:250000,2A:100000",
        "description": "Category income limit",
    }
    assert evaluate_rule({"category": "1", "family_income": ""}, rule) == "unknown"
    assert evaluate_rule({"category": "", "family_income": "100000"}, rule) == "unknown"
    assert evaluate_rule({"category": "1", "family_income": "invalid"}, rule) == "unknown"
    assert evaluate_rule({"category": "3A", "family_income": "100000"}, rule) == "fail"


def test_missing_rule_is_more_information_needed():
    scheme = {"id": 1, "name": "Test Scheme", "active": 1, "last_verified": "2026-12-14"}
    rule = {"field": "percentile_12", "operator": "gt", "value": "80", "description": "Percentile"}
    results = evaluate_profile({}, [scheme], {1: [rule]})
    assert results[0]["status"] == "more information needed"


def test_scheme_with_no_rules_needs_more_information():
    scheme = {"id": 1, "name": "Unconfigured Scheme", "active": 1}
    results = evaluate_profile({}, [scheme], {})
    assert results[0]["status"] == "more information needed"
    assert results[0]["unknown"] == ["No eligibility rules are configured for this scheme."]


def test_malformed_category_income_limit_returns_unknown():
    rule = {
        "field": "category_income",
        "operator": "category_lte",
        "value": "1:250000,2A:not-a-number",
        "description": "Category income limit",
    }
    assert evaluate_rule({"category": "1", "family_income": "200000"}, rule) == "unknown"


def test_category_2a_income_boundary():
    rule = {
        "field": "category_income",
        "operator": "category_lte",
        "value": "2A:100000",
        "description": "Category income limit",
    }
    assert evaluate_rule({"category": "2A", "family_income": "100000"}, rule) == "pass"
    assert evaluate_rule({"category": "2A", "family_income": "100001"}, rule) == "fail"
