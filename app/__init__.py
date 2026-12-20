import os
from flask import Flask, request
from flask_wtf.csrf import CSRFProtect


def create_app(test_config=None):
    is_testing = bool((test_config or {}).get("TESTING", False))
    if os.getenv("FLASK_ENV") == "production" and not is_testing:
        missing = [
            name for name in ("SECRET_KEY", "ADMIN_PASSWORD")
            if not os.getenv(name, "").strip()
        ]
        if missing:
            required = " and ".join(missing)
            raise RuntimeError(
                f"FLASK_ENV=production requires {required} to be set in the environment."
            )

    instance_path = (test_config or {}).get("INSTANCE_PATH")
    app = Flask(__name__, instance_path=instance_path) if instance_path else Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "development-only-key"),
        ADMIN_PASSWORD=os.getenv("ADMIN_PASSWORD", "admin123"),
        DATABASE=os.path.join(app.instance_path, "scholarcheck.db"),
    )

    if test_config:
        app.config.update(test_config)

    app.config.setdefault("WTF_CSRF_ENABLED", not app.config.get("TESTING", False))
    CSRFProtect(app)

    app.config.setdefault("SESSION_COOKIE_HTTPONLY", True)
    app.config.setdefault("SESSION_COOKIE_SAMESITE", "Lax")
    app.config.setdefault("SESSION_COOKIE_SECURE", os.getenv("FLASK_ENV") == "production")

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), camera=(), microphone=()")
        if request.is_secure and not app.config.get("TESTING"):
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        return response

    os.makedirs(app.instance_path, exist_ok=True)

    from . import database
    database.init_app(app)

    from .routes import register_routes
    register_routes(app)

    return app
