import math
from datetime import datetime

from flask import abort, flash, redirect, render_template, request, session, url_for

from .auth import ensure_admin, verify_admin
from .database import get_db
from .engine import evaluate_profile
from .validation import validate_profile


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
        eligible_groups = {}
        for result in results:
            if result["status"] == "eligible":
                group = result["scheme"]["exclusive_group"]
                if group:
                    eligible_groups.setdefault(group, []).append(result["scheme"]["name"])
        exclusive_warnings = [names for names in eligible_groups.values() if len(names) > 1]
        return render_template("results.html", profile=profile, results=results, exclusive_warnings=exclusive_warnings)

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
            ensure_admin("admin", app.config.get("ADMIN_PASSWORD", "admin123"))
            if verify_admin(username, password):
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

    @app.route("/admin/scheme", methods=["POST"])
    def add_scheme():
        if not session.get("admin"):
            abort(403)

        fields = (
            "name", "provider", "benefit", "documents", "application_link",
            "source_link", "last_verified", "deadline", "exclusive_group",
        )
        values = {field: request.form.get(field, "").strip() for field in fields}
        required = ("name", "provider", "benefit", "documents", "application_link", "source_link", "last_verified")
        missing = [field for field in required if not values[field]]
        validation_error = validate_admin_scheme(values)
        if missing or validation_error:
            if validation_error:
                flash(validation_error, "error")
            else:
                flash("Complete all required scheme fields.", "error")
            return redirect(url_for("admin_dashboard"))

        db = get_db()
        db.execute("""
            INSERT INTO schemes
                (name, provider, benefit, documents, application_link,
                 source_link, last_verified, active, deadline, exclusive_group)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (
            values["name"], values["provider"], values["benefit"], values["documents"],
            values["application_link"], values["source_link"],
            values["last_verified"], values["deadline"] or None,
            values["exclusive_group"] or None,
        ))
        db.commit()
        flash("Scheme added", "success")
        return redirect(url_for("admin_dashboard"))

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
            fields = ("name", "provider", "benefit", "documents", "application_link", "source_link", "last_verified", "deadline", "exclusive_group")
            values_dict = {field: request.form.get(field, "").strip() for field in fields}
            validation_error = validate_admin_scheme(values_dict)
            if validation_error:
                flash(validation_error, "error")
                return redirect(url_for("edit_scheme", scheme_id=scheme_id))
            values = tuple(values_dict[field] or None for field in fields)

            db.execute("""
                UPDATE schemes
                SET name=?, provider=?, benefit=?, documents=?, application_link=?,
                    source_link=?, last_verified=?, deadline=?, exclusive_group=?
                WHERE id=?
            """, (*values, scheme_id))

            old_value = " | ".join(f"{field}={scheme[field]}" for field in fields)
            new_value = " | ".join(f"{field}={values_dict[field]}" for field in fields)
            db.execute("""
                INSERT INTO change_log (admin, scheme_id, rule_id, old_value, new_value, timestamp)
                VALUES (?, ?, NULL, ?, ?, ?)
            """, ("admin", scheme_id, old_value, new_value, datetime.now().isoformat(timespec="seconds")))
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

        validation_error = validate_admin_rule(field, operator, value, description)
        if validation_error:
            flash(validation_error, "error")
            return redirect(url_for("edit_scheme", scheme_id=rule["scheme_id"]))

        if field not in ALLOWED_RULE_FIELDS or operator not in ALLOWED_OPERATORS:
            flash("Unsupported rule field or operator", "error")
            return redirect(url_for("edit_scheme", scheme_id=rule["scheme_id"]))

        db.execute("""
            UPDATE rules SET field=?, operator=?, value=?, description=? WHERE id=?
        """, (field, operator, value, description, rule_id))
        old_value = f"field={rule['field']};operator={rule['operator']};value={rule['value']};description={rule['description']}"
        new_value = f"field={field};operator={operator};value={value};description={description}"
        db.execute("""
            INSERT INTO change_log (admin, scheme_id, rule_id, old_value, new_value, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ("admin", rule["scheme_id"], rule_id, old_value, new_value, datetime.now().isoformat(timespec="seconds")))
        db.commit()
        flash("Rule updated", "success")
        return redirect(url_for("edit_scheme", scheme_id=rule["scheme_id"]))

    @app.route("/admin/scheme/<int:scheme_id>/rule", methods=["POST"])
    def add_rule(scheme_id):
        if not session.get("admin"):
            abort(403)

        db = get_db()
        scheme = db.execute("SELECT id FROM schemes WHERE id = ?", (scheme_id,)).fetchone()
        if scheme is None:
            abort(404)

        field = request.form.get("field", "").strip()
        operator = request.form.get("operator", "").strip()
        value = request.form.get("value", "").strip()
        description = request.form.get("description", "").strip()
        validation_error = validate_admin_rule(field, operator, value, description)
        if validation_error:
            flash(validation_error, "error")
            return redirect(url_for("edit_scheme", scheme_id=scheme_id))

        cursor = db.execute("""
            INSERT INTO rules (scheme_id, field, operator, value, description)
            VALUES (?, ?, ?, ?, ?)
        """, (scheme_id, field, operator, value, description))
        rule_id = cursor.lastrowid
        new_value = f"field={field};operator={operator};value={value};description={description}"
        db.execute("""
            INSERT INTO change_log (admin, scheme_id, rule_id, old_value, new_value, timestamp)
            VALUES (?, ?, ?, '', ?, ?)
        """, ("admin", scheme_id, rule_id, new_value, datetime.now().isoformat(timespec="seconds")))
        db.commit()
        flash("Rule added", "success")
        return redirect(url_for("edit_scheme", scheme_id=scheme_id))

    @app.route("/admin/rule/<int:rule_id>/delete", methods=["POST"])
    def delete_rule(rule_id):
        if not session.get("admin"):
            abort(403)

        db = get_db()
        rule = db.execute("SELECT * FROM rules WHERE id = ?", (rule_id,)).fetchone()
        if rule is None:
            abort(404)

        old_value = f"field={rule['field']};operator={rule['operator']};value={rule['value']};description={rule['description']}"
        db.execute("""
            INSERT INTO change_log (admin, scheme_id, rule_id, old_value, new_value, timestamp)
            VALUES (?, ?, ?, ?, 'Rule deleted', ?)
        """, ("admin", rule["scheme_id"], rule_id, old_value, datetime.now().isoformat(timespec="seconds")))
        db.execute("DELETE FROM rules WHERE id = ?", (rule_id,))
        db.commit()
        flash("Rule deleted", "success")
        return redirect(url_for("edit_scheme", scheme_id=rule["scheme_id"]))

    @app.route("/admin/logout")
    def admin_logout():
        session.clear()
        return redirect(url_for("index"))


ALLOWED_RULE_FIELDS = {
    "course_level", "course_mode", "admission_year", "gender", "category",
    "course_discipline", "has_disability", "category_income", "family_income",
    "percentile_12", "disability", "domicile",
    "girls_in_family", "other_scholarship",
}
ALLOWED_OPERATORS = {"eq", "gt", "gte", "lt", "lte", "in", "category_lte"}
NUMERIC_RULE_FIELDS = {"family_income", "percentile_12", "disability", "girls_in_family"}


def validate_admin_scheme(values):
    required = ("name", "provider", "benefit", "documents", "application_link", "source_link", "last_verified")
    if any(not values.get(field, "").strip() for field in required):
        return "Complete all required scheme fields."

    for field in ("application_link", "source_link"):
        if not values[field].startswith(("http://", "https://")):
            return f"{field.replace('_', ' ').title()} must be a valid URL."

    for field in ("last_verified", "deadline"):
        value = values.get(field, "")
        if value:
            try:
                datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                return f"{field.replace('_', ' ').title()} must use YYYY-MM-DD format."

    return None


def validate_admin_rule(field, operator, value, description):
    if field not in ALLOWED_RULE_FIELDS:
        return "Unsupported rule field."
    if operator not in ALLOWED_OPERATORS:
        return "Unsupported rule operator."
    if not value or not description:
        return "Rule value and description are required."

    if field in NUMERIC_RULE_FIELDS:
        try:
            number = float(value)
        except ValueError:
            return "Numeric rule fields require a numeric value."
        if not math.isfinite(number):
            return "Numeric rule fields require a finite value."

    if operator == "category_lte":
        parts = value.split(",")
        if not parts:
            return "Category income limit format is invalid."
        for part in parts:
            category, separator, limit = part.partition(":")
            if not separator or not category or not limit:
                return "Category income limits must use CATEGORY:LIMIT format."
            try:
                number = float(limit)
            except ValueError:
                return "Category income limits must contain numeric limits."
            if not math.isfinite(number):
                return "Category income limits must contain finite numeric limits."

    return None


def collect_profile(form):
    has_disability = form.get("has_disability", "").strip().lower()
    return {
        "course_level": form.get("course_level", "").strip(),
        "course_discipline": form.get("course_discipline", "").strip(),
        "course_mode": form.get("course_mode", "").strip(),
        "admission_year": form.get("admission_year", "").strip(),
        "gender": form.get("gender", "").strip(),
        "category": form.get("category", "").strip(),
        "family_income": form.get("family_income", "").strip(),
        "percentile_12": form.get("percentile_12", "").strip(),
        "has_disability": has_disability,
        "disability": "0" if has_disability == "no" else form.get("disability", "").strip(),
        "domicile": form.get("domicile", "").strip(),
        "girls_in_family": form.get("girls_in_family", "").strip(),
        "other_scholarship": form.get("other_scholarship", "").strip(),
    }
