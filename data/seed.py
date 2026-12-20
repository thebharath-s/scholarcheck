import argparse
import json
import sqlite3
from pathlib import Path


def seed_database(db, seed_path=None, force=False):
    seed_path = seed_path or Path(__file__).with_name("schemes_seed.json")
    with open(seed_path, "r", encoding="utf-8") as seed_file:
        schemes = json.load(seed_file)

    for scheme in schemes:
        existing = db.execute(
            "SELECT id FROM schemes WHERE name = ?", (scheme["name"],)
        ).fetchone()

        if existing and force:
            scheme_id = existing["id"]
            db.execute("""
                UPDATE schemes
                SET provider=?, benefit=?, documents=?, application_link=?,
                    source_link=?, last_verified=?, deadline=?, exclusive_group=?
                WHERE id=?
            """, (
                scheme["provider"], scheme["benefit"], scheme["documents"],
                scheme["application_link"], scheme["source_link"],
                scheme["last_verified"], scheme["deadline"], scheme.get("exclusive_group"), scheme_id,
            ))
            db.execute("DELETE FROM rules WHERE scheme_id = ?", (scheme_id,))
        else:
            if existing:
                scheme_id = existing["id"]
                continue
            cursor = db.execute("""
                INSERT INTO schemes
                    (name, provider, benefit, documents, application_link,
                     source_link, last_verified, deadline, exclusive_group)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                scheme["name"], scheme["provider"], scheme["benefit"],
                scheme["documents"], scheme["application_link"], scheme["source_link"],
                scheme["last_verified"], scheme["deadline"], scheme.get("exclusive_group"),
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


def main(argv=None, database_path=None):
    parser = argparse.ArgumentParser(description="Seed scholarship schemes and eligibility rules.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace existing seeded scheme data and rules with the seed file.",
    )
    args = parser.parse_args(argv)

    database_path = database_path or Path(__file__).resolve().parents[1] / "instance" / "scholarcheck.db"
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    try:
        connection.row_factory = sqlite3.Row
        schema_path = Path(__file__).with_name("schema.sql")
        connection.executescript(schema_path.read_text(encoding="utf-8"))
        scheme_columns = {row[1] for row in connection.execute("PRAGMA table_info(schemes)").fetchall()}
        if "exclusive_group" not in scheme_columns:
            connection.execute("ALTER TABLE schemes ADD COLUMN exclusive_group TEXT")
        seed_database(connection, force=args.force)
    finally:
        connection.close()


if __name__ == "__main__":
    main()
