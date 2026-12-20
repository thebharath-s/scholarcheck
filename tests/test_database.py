import sqlite3
from pathlib import Path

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


def test_fresh_instance_path_is_created_and_seeded(tmp_path):
    instance_path = tmp_path / "fresh-instance"
    database_path = instance_path / "scholarcheck.db"
    assert not database_path.exists()

    app = create_app({
        "TESTING": True,
        "INSTANCE_PATH": str(instance_path),
    })

    assert instance_path.is_dir()
    assert database_path.is_file()
    with app.app_context():
        from app.database import get_db

        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM schemes").fetchone()[0] == 5
        assert db.execute("SELECT COUNT(*) FROM rules").fetchone()[0] == 20


def test_production_requires_secret_environment_variables(tmp_path, monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)

    with pytest.raises(RuntimeError, match="SECRET_KEY and ADMIN_PASSWORD"):
        create_app({
            "DATABASE": str(tmp_path / "production.db"),
        })


def test_production_starts_when_secret_environment_variables_are_set(tmp_path, monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "test-placeholder-secret")
    monkeypatch.setenv("ADMIN_PASSWORD", "test-placeholder-admin-password")

    app = create_app({
        "TESTING": False,
        "DATABASE": str(tmp_path / "production.db"),
    })

    assert app.config["SECRET_KEY"] == "test-placeholder-secret"
    assert app.test_client().get("/").status_code == 200


def test_testing_mode_skips_production_environment_guard(tmp_path, monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)

    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "testing.db"),
    })

    assert app.test_client().get("/").status_code == 200


def test_schema_contains_change_log_and_exclusive_group(app):
    with app.app_context():
        from app.database import get_db
        db = get_db()
        scheme_columns = {row[1] for row in db.execute("PRAGMA table_info(schemes)").fetchall()}
        assert "exclusive_group" in scheme_columns
        assert db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='change_log'").fetchone()[0] == 1


def test_schema_has_no_not_not_null_typo():
    schema = (Path(__file__).resolve().parents[1] / "data" / "schema.sql").read_text(encoding="utf-8")
    assert "NOT NOT NULL" not in schema


def test_existing_database_is_migrated_with_exclusive_group(tmp_path):
    database_path = tmp_path / "legacy.db"
    connection = sqlite3.connect(database_path)
    connection.executescript("""
        CREATE TABLE schemes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            provider TEXT NOT NULL,
            benefit TEXT NOT NULL,
            documents TEXT NOT NULL,
            application_link TEXT NOT NULL,
            source_link TEXT NOT NULL,
            last_verified TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1,
            deadline TEXT
        );
        INSERT INTO schemes (
            name, provider, benefit, documents, application_link,
            source_link, last_verified, active, deadline
        ) VALUES (
            'Legacy scheme', 'Provider', 'Benefit', 'Documents',
            'https://example.com/apply', 'https://example.com/source',
            '2026-12-20', 1, NULL
        );
    """)
    connection.close()

    app = create_app({
        "TESTING": True,
        "DATABASE": str(database_path),
    })

    with app.app_context():
        from app.database import get_db

        db = get_db()
        columns = {row[1] for row in db.execute("PRAGMA table_info(schemes)")}
        assert "exclusive_group" in columns
        assert db.execute(
            "SELECT name FROM schemes WHERE name = 'Legacy scheme'"
        ).fetchone()["name"] == "Legacy scheme"


def test_seed_preserves_existing_scheme_and_rules_without_force(app):
    with app.app_context():
        from app.database import get_db
        from data.seed import seed_database

        db = get_db()
        scheme = db.execute(
            "SELECT id FROM schemes WHERE name = 'PM-USP Central Sector Scholarship'"
        ).fetchone()
        scheme_id = scheme["id"]
        db.execute(
            "UPDATE schemes SET provider = 'Local override' WHERE id = ?",
            (scheme_id,),
        )
        db.execute(
            "UPDATE rules SET value = '999' WHERE scheme_id = ? AND field = 'percentile_12'",
            (scheme_id,),
        )
        db.commit()

        seed_database(db)
        assert db.execute(
            "SELECT provider FROM schemes WHERE id = ?", (scheme_id,)
        ).fetchone()["provider"] == "Local override"
        assert db.execute(
            "SELECT value FROM rules WHERE scheme_id = ? AND field = 'percentile_12'",
            (scheme_id,),
        ).fetchone()["value"] == "999"

        seed_database(db, force=True)
        assert db.execute(
            "SELECT provider FROM schemes WHERE id = ?", (scheme_id,)
        ).fetchone()["provider"] == "Ministry of Education"
        assert db.execute(
            "SELECT value FROM rules WHERE scheme_id = ? AND field = 'percentile_12'",
            (scheme_id,),
        ).fetchone()["value"] == "80"


def test_seed_cli_requires_force_to_replace_existing_rules(tmp_path):
    from data.seed import main

    database_path = tmp_path / "seed-cli.db"
    main([], database_path=database_path)
    connection = sqlite3.connect(database_path)
    connection.execute(
        "UPDATE rules SET value = '999' WHERE field = 'percentile_12'"
    )
    connection.commit()
    connection.close()

    main([], database_path=database_path)
    connection = sqlite3.connect(database_path)
    assert connection.execute(
        "SELECT value FROM rules WHERE field = 'percentile_12'"
    ).fetchone()[0] == "999"
    connection.close()

    main(["--force"], database_path=database_path)
    connection = sqlite3.connect(database_path)
    assert connection.execute(
        "SELECT value FROM rules WHERE field = 'percentile_12'"
    ).fetchone()[0] == "80"
    connection.close()


def test_admin_password_is_hashed(app):
    with app.app_context():
        from app.database import get_db
        from app.auth import ensure_admin, verify_admin

        ensure_admin("admin", "admin123")
        db = get_db()
        row = db.execute("SELECT password_hash FROM admins WHERE username = 'admin'").fetchone()
        assert row["password_hash"].startswith("pbkdf2:")
        assert verify_admin("admin", "admin123")
