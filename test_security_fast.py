"""test_security_fast.py — 6 parallel logins to trip the limiter quickly.

Rate limit is 5/min POST-only. Firing 6 requests at once:
- 5 reach the DB (~10s each, but parallel → ~10s wall)
- 6th gets 429 before hitting the DB (instant)
"""
import re
import requests
from concurrent.futures import ThreadPoolExecutor

BASE = "http://127.0.0.1:5000"

# 1. GET /login once — extract CSRF token + session cookie
s0 = requests.Session()
r = s0.get(f"{BASE}/login", timeout=15)
m = re.search(r'<meta name="csrf-token" content="([^"]+)"', r.text)
if not m:
    print("❌ CSRF token not found in /login HTML")
    raise SystemExit(1)
csrf = m.group(1)
cookies = s0.cookies.get_dict()
print(f"csrf loaded: {csrf[:10]}...  cookies: {len(cookies)}")


def attempt(n):
    try:
        resp = requests.post(
            f"{BASE}/login",
            data={
                "login_input": "nouser_test@example.com",
                "password": "wrong-password",
                "csrf_token": csrf,
            },
            cookies=cookies,
            allow_redirects=False,
            timeout=30,
        )
        code = resp.status_code
        note = "429 TOO MANY" if code == 429 else (
            "invalid creds" if "Invalid credentials" in resp.text else ""
        )
        return n, code, note
    except Exception as e:
        return n, "ERR", str(e)[:60]


print("Firing 6 parallel POST /login...")
with ThreadPoolExecutor(max_workers=6) as ex:
    results = list(ex.map(attempt, range(1, 7)))

print("\nResults:")
for n, code, note in sorted(results, key=lambda x: (isinstance(x[1], str), x[1] if isinstance(x[1], int) else 999, x[0])):
    print(f"  attempt {n}: HTTP {code}  {note}")

codes = [c for _, c, _ in results]
print(f"\nStatus codes: {codes}")
print("✅ 429 fired" if 429 in codes else "❌ no 429 — limiter not triggering")