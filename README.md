# KAZE 2.6.2 polish

Same Flask app. Fixes plus a Statistics page.

## Fixes
- Stock edit saves SKU and category.
- Stock table shows SKU and category.
- Low-stock highlight uses your Settings threshold, not a hardcoded 10.
- Stock page size uses Settings rows-per-page.
- Removed invalid nested quantity form inside the stock bulk form.
- Tasks empty row spans all columns.
- Money filter uses Settings currency; format is cached on the request.
- Fake sidebar integrations replaced with Team / Activity / Settings / Backup.
- Documents outside AI call removed; local notes draft instead.

## New
- Statistics page (/stats): count, total, average, min, max tables plus bar and doughnut charts.
- Date filter for sales, expenses, and cash.
- Dashboard quick statistics table.
- Reports links through to Statistics.

## Run
Put HTML in templates/. Set DATABASE_URL. pip install -r requirements.txt then gunicorn app:app.


## Services (v2.9.0)
Catalog and bookings for teaching, coaching, tutoring, repairs, and similar work.
Mark a session done to record the fee as income in the currency from Settings.
Enable the Services module in Settings if you use Custom mode.


## Stripe (v2.9.1)
Set STRIPE_SECRET_KEY and STRIPE_PUBLISHABLE_KEY on Render, or paste keys in Settings.
Optional STRIPE_WEBHOOK_SECRET for `/webhooks/stripe` (event: checkout.session.completed).
Currency follows Settings → currency code (USD, ZMW, ZAR, …).

## Security (Phase 2)
Required for any real deployment:
- `SECRET_KEY` — long random string (e.g. `python -c "import secrets; print(secrets.token_hex(32))"`). Without it the app generates a temporary key and warns on stderr.
- Behind HTTPS set `SESSION_COOKIE_SECURE=1` so session and remember-me cookies are marked Secure.
- Do **not** set `FLASK_DEBUG=1` on a public host. Local only.
- Stripe / payment secrets: prefer environment variables (`STRIPE_SECRET_KEY`, etc.). Values stored in Settings are a fallback only.

Local development without a secret: set `FLASK_ENV=development` or `KAZE_ALLOW_DEV_SECRET=1` to allow the old insecure fallback (still prints a warning).

## Logging (Phase 4)
The app uses the standard `logging` module (`logger = logging.getLogger('kaze')`).
Errors and warnings that previously went to `print()` now go through the logger
(stream handler, INFO level by default). Configure via standard Python logging
or your process manager (gunicorn, systemd, Render logs, etc.).

## Legal (Phase 5)
- On-disk files must be named `LICENCE` and `TERMS_OF_SERVICE` (no "- Copy" suffix).
- `LEGAL_VERSION` in app.py is **5.1.0**. Users who accepted an older version will be asked to re-accept.
- Do not ship only `LICENCE - Copy.txt`; the app will not find it.

## Styles (Phase 6)
Static CSS lives in `static/css/kaze-app.css`. Do not delete it — `base.html` links it.
Jinja-driven font/theme overrides remain inside `templates/base.html`.

## Migrations (Phase 7)
Schema is applied by `migrations.py` (ordered versions, table `kaze_schema_meta`).
Baseline v1 matches the historical `init_db` SQL. Add new changes as `apply_v2`, `apply_v3`, … and append them to `MIGRATIONS`.

## Auth blueprint (Phase 8)
Authentication and legal pages live in `auth_bp.py` (blueprint name `auth`).
Use `url_for('auth.login')`, `auth.signup`, `auth.logout`, `auth.legal_licence`, etc.

## UI (Phase 9)
`static/css/kaze-futuristic.css` adds the modern/futuristic look on top of `kaze-app.css`.
Both files must ship with the app. Animations disable when the user prefers reduced motion.
