import json
import sqlite3
from pathlib import Path


def seed_database(db, seed_path=None):
    if db.execute("SELECT COUNT(*) FROM schemes").fetchone()[0] > 0:
        return

    seed_path = seed_path or Path(__file__).with_name("schemes_seed.json")
    with open(seed_path, "r", encoding="utf-8") as seed_file:
        schemes = json.load(seed_file)

    for scheme in schemes:
        cursor = db.execute("""
            INSERT INTO schemes
                (name, provider, benefit, documents, application_link,
                 source_link, last_verified, deadline)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            scheme["name"], scheme["provider"], scheme["benefit"],
            scheme["documents"], scheme["application_link"], scheme["source_link"],
            scheme["last_verified"], scheme["deadline"],
        ))
        scheme_id = cursor.lastrowid
        db.executemany("""
            INSERT INTO rules (scheme_id, field, operator, value, description)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (scheme_id, rule["field"], rule["operator"], rule["value"], rule["description"])
            for rule in scheme["rules"]
        ])

    db.commit()


if __name__ == "__main__":
    database_path = Path(__file__).resolve().parents[1] / "instance" / "scholarcheck.db"
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    schema_path = Path(__file__).with_name("schema.sql")
    connection.executescript(schema_path.read_text(encoding="utf-8"))
    seed_database(connection)
    connection.close()
