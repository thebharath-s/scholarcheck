import math


def validate_profile(profile):
    errors = {}
    allowed_values = {
        "category": {"", "general", "1", "2A", "3A", "3B", "SC", "ST"},
        "course_level": {"degree", "diploma", "post_matric", "other"},
        "course_discipline": {"engineering", "other"},
        "course_mode": {"regular", "lateral", "distance"},
        "admission_year": {"first", "second", "second_lateral", "third", "later"},
        "gender": {"female", "male", "other"},
        "domicile": {"karnataka", "other"},
        "other_scholarship": {"yes", "no"},
        "has_disability": {"yes", "no"},
    }
    required_fields = (
        "course_level",
        "course_discipline",
        "course_mode",
        "admission_year",
        "gender",
        "domicile",
        "other_scholarship",
        "has_disability",
    )

    for field in required_fields:
        if not profile.get(field):
            errors[field] = "Please complete this field."

    for field, values in allowed_values.items():
        value = profile.get(field, "")
        if value and value not in values:
            errors[field] = "Select a valid option."

    if profile.get("has_disability") == "yes" and not profile.get("disability"):
        errors["disability"] = "Please enter your disability percentage."

    for field in ("family_income", "percentile_12", "disability", "girls_in_family"):
        value = profile.get(field)
        if value:
            try:
                number = float(value)
            except (TypeError, ValueError):
                errors[field] = "Enter a valid number."
                continue

            if not math.isfinite(number):
                errors[field] = "Enter a valid number."
                continue

            if number < 0:
                errors[field] = "Value cannot be negative."
            if field in ("percentile_12", "disability") and number > 100:
                errors[field] = "Value must be between 0 and 100."

    return errors
