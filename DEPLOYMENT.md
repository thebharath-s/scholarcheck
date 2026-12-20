# Deployment

## HTTPS

Deploy behind an HTTPS reverse proxy or platform edge such as Render. The application uses ProxyFix and adds HSTS on secure requests.

Set environment variables:

- `SECRET_KEY`: a strong random value
- `ADMIN_PASSWORD`: a strong administrator password
- `FLASK_ENV=production`

## SQLite

SQLite is suitable for the prototype and low-traffic deployment. Mount `/app/instance` as persistent storage; the database file must not be stored in a disposable container filesystem.

## MySQL scaling migration

When traffic or concurrent writes require MySQL:

1. Export `schemes`, `rules`, `rule_audit`, `verification_audit`, and `usability_responses`.
2. Convert SQLite schema types and booleans to MySQL-compatible types.
3. Replace the SQLite connection in `app/database.py` with a MySQL/SQLAlchemy-backed database layer.
4. Run migration scripts in a transaction and validate all `scheme_id` foreign keys.
5. Re-run the pytest suite against a temporary MySQL database.

Do not switch databases before implementing a tested migration and backup/restore procedure.
