def evaluate_profile(profile, schemes, rules_by_scheme):
    results = []

    for scheme in schemes:
        failed = []
        unknown = []
        passed = []

        rules = rules_by_scheme.get(scheme["id"], [])
        if not rules:
            unknown.append("No eligibility rules are configured for this scheme.")

        for rule in rules:
            outcome = evaluate_rule(profile, rule)
            if outcome == "fail":
                failed.append(rule["description"])
            elif outcome == "unknown":
                unknown.append(rule["description"])
            else:
                passed.append(rule["description"])

        if failed:
            status = "not eligible"
        elif unknown:
            status = "more information needed"
        else:
            status = "eligible"

        results.append({
            "scheme": scheme,
            "status": status,
            "passed": passed,
            "failed": failed,
            "unknown": unknown,
        })

    return sort_results(results)


def evaluate_rule(profile, rule):
    field = rule["field"]
    operator = rule["operator"]
    expected = rule["value"]
    actual = profile.get(field)

    if operator == "category_lte":
        category = str(profile.get("category", "")).strip()
        income = profile.get("family_income")
        limits = {}
        try:
            for entry in expected.split(","):
                key, _, limit = entry.strip().partition(":")
                if key and limit:
                    limits[key.lower()] = float(limit)
        except (AttributeError, TypeError, ValueError):
            return "unknown"
        if not category or income in (None, ""):
            return "unknown"
        category_limit = limits.get(category.lower())
        if category_limit is None:
            return "fail"
        try:
            return "pass" if float(income) <= category_limit else "fail"
        except (TypeError, ValueError):
            return "unknown"

    if actual is None or actual == "":
        return "unknown"

    if operator == "eq":
        result = str(actual).lower() == str(expected).lower()
    elif operator in ("gt", "gte", "lt", "lte"):
        try:
            actual_number = float(actual)
            expected_number = float(expected)
        except (TypeError, ValueError):
            return "unknown"

        result = {
            "gt": actual_number > expected_number,
            "gte": actual_number >= expected_number,
            "lt": actual_number < expected_number,
            "lte": actual_number <= expected_number,
        }[operator]
    elif operator == "in":
        choices = [choice.strip().lower() for choice in expected.split(",")]
        result = str(actual).lower() in choices
    else:
        result = False

    return "pass" if result else "fail"


def sort_results(results):
    rank = {"eligible": 0, "more information needed": 1, "not eligible": 2}

    def key(item):
        if item["status"] != "eligible":
            return (rank[item["status"]], "", 0, str(item["scheme"]["name"]))

        scheme = item["scheme"]
        deadline = str(scheme["deadline"] or "9999-12-31")

        import re
        benefit_text = str(scheme["benefit"])
        amounts = [
            int(value.replace(",", ""))
            for value in re.findall(r"(?:₹|Rs\.?\s*)([\d,]+)", benefit_text)
        ]
        benefit_amount = max(amounts, default=0)
        return (0, deadline, -benefit_amount, str(scheme["name"]))

    return sorted(results, key=key)
