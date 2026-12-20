def validate_profile(profile):
    errors = {}
    required_fields = (
        "course_level",
        "course_mode",
        "admission_year",
        "gender",
        "domicile",
        "other_scholarship",
    )

    for field in required_fields:
        if not profile.get(field):
            errors[field] = "Please complete this field."

    for field in ("family_income", "percentile_12", "disability", "girls_in_family"):
        value = profile.get(field)
        if value:
            try:
                number = float(value)
            except (TypeError, ValueError):
                errors[field] = "Enter a valid number."
                continue

            if number < 0:
                errors[field] = "Value cannot be negative."
            if field in ("percentile_12", "disability") and number > 100:
                errors[field] = "Value must be between 0 and 100."

    return errors
