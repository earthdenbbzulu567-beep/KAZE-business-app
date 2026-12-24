#!/usr/bin/env python3
"""
KAZE Automator — Companion checks
Run by .github/workflows/python-app.yml on every push to master.

Checks:
  1. Import      — import app with dummy env vars
  2. Template    — all Jinja templates parse
  3. Route       — every url_for() in templates + py references a real endpoint
  4. Critical    — key endpoints exist in url_map
  5. Smoke       — Flask test client hits key GET routes, expects 200/302/503
"""
import os
import sys
import re
from pathlib import Path

# Make the repo root importable so `import app` finds app.py.
# The script lives in scripts/, so Python's default sys.path only includes
# scripts/ — not the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault('SECRET_KEY', 'ci-test-secret-not-for-production')
os.environ.setdefault('DATABASE_URL', 'postgresql://ci:ci@localhost:5432/ci')
os.environ.setdefault('FLASK_ENV', 'testing')


def fail(msg):
    print(f"\n❌ {msg}")
    sys.exit(1)


print("🛡️  KAZE Automator — Companion checks\n")

# ── 1. Import ──────────────────────────────────────────────────────────
print("[1/5] Import check — importing app.py...")
try:
    import app as app_module
except Exception as e:
    import traceback
    traceback.print_exc()
    fail(f"import app failed: {e}")
print("     ✅ app.py imports cleanly\n")

# ── 2. Template compile ────────────────────────────────────────────────
print("[2/5] Template compile — parsing templates/*.html...")
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('templates'))
html_files = sorted(Path('templates').glob('*.html'))
if not html_files:
    fail("No templates found in templates/")

errors = []
for tpl in html_files:
    try:
        env.parse(tpl.read_text(encoding='utf-8'))
    except Exception as e:
        errors.append((tpl.name, str(e)))

if errors:
    for name, err in errors:
        print(f"     ❌ {name}: {err}")
    fail(f"{len(errors)} template(s) failed to parse")
print(f"     ✅ All {len(html_files)} templates parse cleanly\n")

# ── 3. Route check ─────────────────────────────────────────────────────
print("[3/5] Route check — verifying url_for() calls...")
flask_app = app_module.app
endpoints = {rule.endpoint for rule in flask_app.url_map.iter_rules()}
print(f"     Registered endpoints: {len(endpoints)}")

missing = []
for tpl in html_files:
    content = tpl.read_text(encoding='utf-8')
    for m in re.finditer(r"url_for\(\s*['\"]([^'\"]+)['\"]", content):
        ep = m.group(1)
        if ep not in endpoints and ep != 'static':
            missing.append((tpl.name, ep))
# Python files that actually declare routes: app.py + any *_bp.py blueprints
route_files = [Path('app.py')] + sorted(Path('.').glob('*_bp.py'))
for py in route_files:
    if not py.exists():
        continue
    content = py.read_text(encoding='utf-8')
    for m in re.finditer(r"url_for\(\s*['\"]([^'\"]+)['\"]", content):
        ep = m.group(1)
        if ep not in endpoints and ep != 'static':
            missing.append((py.name, ep))
            
if missing:
    for name, ep in missing:
        print(f"     ❌ {name}: url_for('{ep}') — endpoint not registered")
    fail(f"{len(missing)} broken url_for() reference(s)")
print("     ✅ All url_for() references point to real endpoints\n")

# ── 4. Critical endpoints ──────────────────────────────────────────────
print("[4/5] Critical endpoints — checking key routes exist...")
critical = [
    'healthz', 'index', 'dashboard',
    'auth.login', 'auth.logout', 'auth.signup',
    'sales', 'stock', 'customers', 'services',
    'payments', 'plans', 'settings',
]
missing_critical = [ep for ep in critical if ep not in endpoints]
if missing_critical:
    for ep in missing_critical:
        print(f"     ❌ Critical endpoint missing: {ep}")
    fail(f"{len(missing_critical)} critical endpoint(s) missing")
print(f"     ✅ All {len(critical)} critical endpoints present\n")

# ── 5. Smoke test ──────────────────────────────────────────────────────
print("[5/5] Smoke test — hitting key routes with Flask test client...")
client = flask_app.test_client()
smoke = [
    ('/',                       [200, 302]),
    ('/login',                  [200]),
    ('/signup',                 [200]),
    ('/dashboard',              [302]),
    ('/healthz',                [200, 503]),
    ('/static/favicon-32.png',  [200]),
    ('/favicon.ico',            [200, 302]),
]

smoke_failures = []
for path, expected in smoke:
    try:
        resp = client.get(path)
        if resp.status_code not in expected:
            smoke_failures.append((path, resp.status_code, expected))
    except Exception as e:
        smoke_failures.append((path, f'exception: {e}', expected))

if smoke_failures:
    for path, actual, expected in smoke_failures:
        print(f"     ❌ GET {path} → {actual}, expected {expected}")
    fail(f"{len(smoke_failures)} smoke test(s) failed")
print(f"     ✅ All {len(smoke)} smoke tests passed\n")

print("🎉 All Automator companion checks passed.")