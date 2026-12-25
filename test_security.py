"""Quick local test of Node 7 companions.
- Rate limit: 11+ wrong logins in <60s → expect 429
- Failed-login audit: rows appear in security_events
- Pool leak check: watch Flask terminal — should see zero 'putconn failed' warnings
"""
import re, time, sys, requests

BASE = "http://127.0.0.1:5000"
s = requests.Session()

# 1. GET /login once → session cookie + CSRF token from meta
r = s.get(f"{BASE}/login")
m = re.search(r'<meta name="csrf-token" content="([^"]+)"', r.text)
if not m:
    print("❌ csrf meta not found in /login HTML"); sys.exit(1)
csrf = m.group(1)
print(f"csrf token loaded: {csrf[:10]}...")

# 2. Rapid wrong-password logins — 12 in ~2.5 seconds
statuses = []
for i in range(1, 13):
    resp = s.post(f"{BASE}/login", data={
        "login_input": "nouser_test@example.com",
        "password": "wrong-password",
        "csrf_token": csrf,
    }, allow_redirects=False)
    statuses.append(resp.status_code)
    tag = "429 TOO MANY REQUESTS" if resp.status_code == 429 else (
          "invalid creds" if "Invalid credentials" in resp.text else "")
    print(f"attempt {i:2d}: HTTP {resp.status_code}  {tag}")
    time.sleep(0.2)

print("\nStatus codes:", statuses)
print("✅ 429 fired" if 429 in statuses else "❌ no 429 — limiter not triggering")