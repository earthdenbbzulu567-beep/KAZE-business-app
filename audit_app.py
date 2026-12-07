import os, re
from pathlib import Path

print("🔍 STARTING KAZE FULL APP AUDIT...\n")

app_code = Path("app.py").read_text(encoding="utf-8")
for bp_file in Path(".").glob("*_bp.py"):
    app_code += "\n" + bp_file.read_text(encoding="utf-8")

# 1. Check for missing templates
print("=== 1. MISSING TEMPLATES (Routes rendering non-existent files) ===")
render_calls = set(re.findall(r"render_template\(['\"]([^'\"]+)['\"]", app_code))
missing_templates = []
for t in render_calls:
    if not Path("templates") / t:
        missing_templates.append(t)
if missing_templates:
    for t in sorted(missing_templates): print(f"  ❌ Missing: {t}")
else:
    print("  ✅ None found.")

# 2. Check for dead templates (Files never rendered)
print("\n=== 2. DEAD TEMPLATES (HTML files never used) ===")
all_html = {f.name for f in Path("templates").glob("*.html")}
dead_html = all_html - render_calls
# Ignore partials/includes (files starting with _)
dead_html = {h for h in dead_html if not h.startswith('_')}
if dead_html:
    for h in sorted(dead_html): print(f"  ⚠️ Unused: {h}")
else:
    print("  ✅ None found.")

# 3. Routes missing @login_required
print("\n=== 3. SECURITY: ROUTES MISSING @login_required ===")
# Match @app.route(...) followed by optional decorators and a def
route_blocks = re.findall(r'(@(?:app|bp|auth)\.route\([^)]*\)(?:\s*@[^\n]+)*\s*def\s+(\w+))', app_code)
unprotected = []
for block, func_name in route_blocks:
    if "@login_required" not in block and "login" not in func_name and "signup" not in func_name and "webhook" not in func_name and "static" not in func_name:
        # Check if it accepts POST (modifies data)
        if "methods" in block and "POST" in block:
            unprotected.append(func_name)

if unprotected:
    for f in sorted(unprotected): print(f"  ⚠️ POST route missing login: {f}")
else:
    print("  ✅ All POST routes seem protected.")

# 4. SQL Injection Risk (F-strings in SQL)
print("\n=== 4. SECURITY: RAW SQL STRING FORMATTING (Injection Risk) ===")
sql_risk = re.findall(r'(cur\.execute\(f[\'"][^\'"]*(SELECT|INSERT|UPDATE|DELETE)[^\'"]*[\'"]|\.execute\([\'"][^\'"]*(SELECT|INSERT|UPDATE|DELETE)[^\'"]*[\'"]\s*%)', app_code, re.IGNORECASE)
if sql_risk:
    print(f"  ❌ Found {len(sql_risk)} potential SQL injection risks using f-strings or % formatting.")
    # (Not printing all lines to avoid massive output, but we know they exist)
else:
    print("  ✅ No obvious SQL injection risks found.")

# 5. Bare exception catches (Silent failures)
print("\n=== 5. SILENT FAILURES (Exception: pass) ===")
silent_excepts = len(re.findall(r'except\s+Exception(?: as \w+)?\s*:\s*pass', app_code))
print(f"  ⚠️ Found {silent_excepts} places where exceptions are silently swallowed.")