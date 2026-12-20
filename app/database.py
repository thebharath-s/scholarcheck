import sqlite3
from pathlib import Path

from flask import g, current_app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    app.teardown_appcontext(close_db)

    with app.app_context():
        db = get_db()
        schema_path = Path(app.root_path).parent / "data" / "schema.sql"
        db.executescript(schema_path.read_text(encoding="utf-8"))
        scheme_columns = {row[1] for row in db.execute("PRAGMA table_info(schemes)").fetchall()}
        if "exclusive_group" not in scheme_columns:
            db.execute("ALTER TABLE schemes ADD COLUMN exclusive_group TEXT")
        db.commit()
        seed_database(db)


def seed_database(db):
    if db.execute("SELECT COUNT(*) FROM schemes").fetchone()[0] > 0:
        return

    from data.seed import seed_database as seed_from_json
    seed_from_json(db)
