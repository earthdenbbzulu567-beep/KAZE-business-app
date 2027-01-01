"""check_audit.py — reads DATABASE_URL from .env, not from the shell."""
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor

env_path = Path('.env')
if not env_path.exists():
    print("❌ .env file not found. Create .env in this folder with:")
    print("   DATABASE_URL=postgres://user:pass@host:port/db?sslmode=require")
    exit(1)

db_url = None
for line in env_path.read_text().splitlines():
    line = line.strip()
    if line.startswith('DATABASE_URL='):
        db_url = line.split('=', 1)[1].strip().strip('"').strip("'")
        break

if not db_url:
    print("❌ DATABASE_URL not found in .env")
    exit(1)

conn = psycopg2.connect(db_url, cursor_factory=RealDictCursor)
cur = conn.cursor()

print("=== last 10 events ===")
cur.execute(
    "SELECT id, event_type, endpoint, ip, details, created_at "
    "FROM security_events ORDER BY id DESC LIMIT 10"
)
for r in cur.fetchall():
    print(dict(r))

print("\n=== totals by type ===")
cur.execute(
    "SELECT event_type, COUNT(*) AS n FROM security_events "
    "GROUP BY event_type ORDER BY n DESC"
)
for r in cur.fetchall():
    print(dict(r))

cur.close()
conn.close()