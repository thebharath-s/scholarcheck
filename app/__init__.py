import os
from flask import Flask, request


def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "development-only-key"),
        ADMIN_PASSWORD=os.getenv("ADMIN_PASSWORD", "admin123"),
        DATABASE=os.path.join(app.instance_path, "scholarcheck.db"),
    )

    if test_config:
        app.config.update(test_config)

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
