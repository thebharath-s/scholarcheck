from flask import abort, flash, redirect, render_template, request, session, url_for

from .database import get_db
from .engine import evaluate_profile


def register_routes(app):
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/check", methods=["POST"])
    def check():
        profile = collect_profile(request.form)
        errors = validate_profile(profile)

        if errors:
            return render_template("index.html", profile=profile, errors=errors)

        db = get_db()
        schemes = db.execute("SELECT * FROM schemes WHERE active = 1 ORDER BY name").fetchall()
        rules_by_scheme = {}
        for scheme in schemes:
            rules_by_scheme[scheme["id"]] = db.execute(
                "SELECT * FROM rules WHERE scheme_id = ?", (scheme["id"],)
            ).fetchall()

        results = evaluate_profile(profile, schemes, rules_by_scheme)
        return render_template("results.html", profile=profile, results=results)

    @app.route("/scheme/<int:scheme_id>")
    def scheme_detail(scheme_id):
        db = get_db()
        scheme = db.execute("SELECT * FROM schemes WHERE id = ?", (scheme_id,)).fetchone()
        if scheme is None:
            abort(404)
        rules = db.execute("SELECT * FROM rules WHERE scheme_id = ?", (scheme_id,)).fetchall()
        return render_template("scheme.html", scheme=scheme, rules=rules)

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            if username == "admin" and password == app.config.get("ADMIN_PASSWORD", "admin123"):
                session["admin"] = True
                return redirect(url_for("admin_dashboard"))
            flash("Invalid administrator credentials", "error")
        return render_template("admin_login.html")

    @app.route("/admin")
    def admin_dashboard():
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        db = get_db()
        schemes = db.execute("SELECT * FROM schemes ORDER BY name").fetchall()
        return render_template("admin.html", schemes=schemes)

    @app.route("/admin/scheme/<int:scheme_id>/toggle", methods=["POST"])
    def toggle_scheme(scheme_id):
        if not session.get("admin"):
            abort(403)
        db = get_db()
        scheme = db.execute("SELECT active FROM schemes WHERE id = ?", (scheme_id,)).fetchone()
        if scheme is None:
            abort(404)
        db.execute("UPDATE schemes SET active = ? WHERE id = ?", (0 if scheme["active"] else 1, scheme_id))
        db.commit()
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/scheme/<int:scheme_id>", methods=["GET", "POST"])
    def edit_scheme(scheme_id):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))

        db = get_db()
        scheme = db.execute("SELECT * FROM schemes WHERE id = ?", (scheme_id,)).fetchone()
        if scheme is None:
            abort(404)

        if request.method == "POST":
            fields = ("name", "provider", "benefit", "documents", "application_link", "source_link", "last_verified", "deadline")
            values = tuple(request.form.get(field, "").strip() or None for field in fields)

            db.execute("""
                UPDATE schemes
                SET name=?, provider=?, benefit=?, documents=?, application_link=?,
                    source_link=?, last_verified=?, deadline=?
                WHERE id=?
            """, (*values, scheme_id))

            db.commit()
            flash("Scheme details updated", "success")
            return redirect(url_for("edit_scheme", scheme_id=scheme_id))

        rules = db.execute("SELECT * FROM rules WHERE scheme_id = ?", (scheme_id,)).fetchall()
        return render_template("admin_edit.html", scheme=scheme, rules=rules)

    @app.route("/admin/rule/<int:rule_id>", methods=["POST"])
    def edit_rule(rule_id):
        if not session.get("admin"):
            abort(403)

        db = get_db()
        rule = db.execute("SELECT * FROM rules WHERE id = ?", (rule_id,)).fetchone()
        if rule is None:
            abort(404)

        field = request.form.get("field", "").strip()
        operator = request.form.get("operator", "").strip()
        value = request.form.get("value", "").strip()
        description = request.form.get("description", "").strip()

        if field not in ALLOWED_RULE_FIELDS or operator not in ALLOWED_OPERATORS:
            flash("Unsupported rule field or operator", "error")
            return redirect(url_for("edit_scheme", scheme_id=rule["scheme_id"]))

        db.execute("""
            UPDATE rules SET field=?, operator=?, value=?, description=? WHERE id=?
        """, (field, operator, value, description, rule_id))
        db.commit()
        flash("Rule updated", "success")
        return redirect(url_for("edit_scheme", scheme_id=rule["scheme_id"]))

    @app.route("/admin/logout")
    def admin_logout():
        session.clear()
        return redirect(url_for("index"))


ALLOWED_RULE_FIELDS = {
    "course_level", "course_mode", "admission_year", "gender", "category",
    "family_income", "percentile_12", "disability", "domicile",
    "girls_in_family", "other_scholarship",
}
ALLOWED_OPERATORS = {"eq", "gt", "gte", "lt", "lte", "in"}


def collect_profile(form):
    return {
        "course_level": form.get("course_level", "").strip(),
        "course_mode": form.get("course_mode", "").strip(),
        "admission_year": form.get("admission_year", "").strip(),
        "gender": form.get("gender", "").strip(),
        "category": form.get("category", "").strip(),
        "family_income": form.get("family_income", "").strip(),
        "percentile_12": form.get("percentile_12", "").strip(),
        "disability": form.get("disability", "").strip(),
        "domicile": form.get("domicile", "").strip(),
        "girls_in_family": form.get("girls_in_family", "").strip(),
        "other_scholarship": form.get("other_scholarship", "").strip(),
    }


def validate_profile(profile):
    errors = {}
    for field in ("course_level", "course_mode", "admission_year", "gender", "domicile", "other_scholarship"):
        if not profile[field]:
            errors[field] = "Please complete this field."

    for field in ("family_income", "percentile_12", "disability", "girls_in_family"):
        value = profile[field]
        if value:
            try:
                number = float(value)
            except ValueError:
                errors[field] = "Enter a valid number."
                continue

            if number < 0:
                errors[field] = "Value cannot be negative."
            if field in ("percentile_12", "disability") and number > 100:
                errors[field] = "Value must be between 0 and 100."

    return errors
