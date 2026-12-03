import re, os
from pathlib import Path

app_code = Path("app.py").read_text(encoding="utf-8")
app_endpoints = set(re.findall(r'@(?:app|bp)\.route\([^)]*\)\s*(?:@\w+[^\n]*\s*)*def\s+([a-zA-Z0-9_]+)', app_code))

template_endpoints = set()
for f in Path("templates").glob("*.html"):
    text = f.read_text(encoding="utf-8")
    matches = re.findall(r"url_for\(['\"]([^'\"]+)['\"]", text)
    for m in matches:
        template_endpoints.add(m)

missing = template_endpoints - app_endpoints
unused = app_endpoints - template_endpoints

print("===== BROKEN LINKS (In HTML, missing in app.py) =====")
if missing:
    for m in sorted(missing):
        print(f"  ❌ {m}")
else:
    print("  None! All links are valid.")

print(f"\n===== UNUSED ROUTES (In app.py, not linked in HTML) =====")
print(f"  (There are {len(unused)} routes defined but not linked. This is usually fine.)")
