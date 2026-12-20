import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "database.db"),
    })


def test_schema_and_seed_create_five_schemes(app):
    with app.app_context():
        from app.database import get_db

        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM schemes").fetchone()[0] == 5
        assert db.execute("SELECT COUNT(*) FROM rules").fetchone()[0] >= 15


def test_admin_password_is_hashed(app):
    with app.app_context():
        from app.database import get_db
        from app.auth import ensure_admin, verify_admin

        ensure_admin("admin", "admin123")
        db = get_db()
        row = db.execute("SELECT password_hash FROM admins WHERE username = 'admin'").fetchone()
        assert row["password_hash"].startswith("pbkdf2:")
        assert verify_admin("admin", "admin123")
