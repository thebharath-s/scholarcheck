def evaluate_profile(profile, schemes, rules_by_scheme):
    results = []

    for scheme in schemes:
        failed = []
        unknown = []
        passed = []

        for rule in rules_by_scheme.get(scheme["id"], []):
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
    return sorted(results, key=lambda item: (rank[item["status"]], item["scheme"]["name"]))
