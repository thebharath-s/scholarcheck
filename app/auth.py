from werkzeug.security import check_password_hash, generate_password_hash

from .database import get_db


def ensure_admin(username, password):
    db = get_db()
    row = db.execute("SELECT password_hash FROM admins WHERE username = ?", (username,)).fetchone()
    if row is None:
        db.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            (username, generate_password_hash(password, method="pbkdf2:sha256")),
        )
        db.commit()
        row = db.execute("SELECT password_hash FROM admins WHERE username = ?", (username,)).fetchone()
    return row


def verify_admin(username, password):
    db = get_db()
    row = db.execute("SELECT password_hash FROM admins WHERE username = ?", (username,)).fetchone()
    return row is not None and check_password_hash(row["password_hash"], password)
