"""Node 5 — per-user analytics cache. Postgres-backed, TTL-based."""
import json
from datetime import datetime


def ensure_cache_table(get_db):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS analytics_cache (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                cache_key TEXT NOT NULL,
                payload TEXT,
                computed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ttl_seconds INTEGER DEFAULT 1800,
                UNIQUE(user_id, cache_key)
            )
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_analytics_cache_user ON analytics_cache (user_id, cache_key)")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def cache_get(get_db, user_id, key):
    """Freshness computed server-side with NOW() — avoids Python/local-vs-UTC clock drift."""
    try:
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT payload, ttl_seconds, "
                "EXTRACT(EPOCH FROM (NOW() - computed_at)) AS age_seconds "
                "FROM analytics_cache WHERE user_id=%s AND cache_key=%s",
                (user_id, key)
            )
            row = cur.fetchone()
            if not row:
                return None, False
            payload = json.loads(row['payload'] or '{}')
            age = float(row['age_seconds'] or 0)
            return payload, age < (row['ttl_seconds'] or 1800)
        finally:
            cur.close()
            conn.close()
    except Exception:
        return None, False


def cache_set(get_db, user_id, key, payload, ttl_seconds=1800):
    try:
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO analytics_cache (user_id, cache_key, payload, computed_at, ttl_seconds)
                VALUES (%s, %s, %s, NOW(), %s)
                ON CONFLICT (user_id, cache_key)
                DO UPDATE SET payload = EXCLUDED.payload, computed_at = NOW(), ttl_seconds = EXCLUDED.ttl_seconds
            """, (user_id, key, json.dumps(payload or {}, default=str), ttl_seconds))
            conn.commit()
        finally:
            cur.close()
            conn.close()
        return True
    except Exception:
        return False


def cache_invalidate(get_db, user_id, key=None):
    try:
        conn = get_db()
        cur = conn.cursor()
        try:
            if key:
                cur.execute("DELETE FROM analytics_cache WHERE user_id=%s AND cache_key=%s", (user_id, key))
            else:
                cur.execute("DELETE FROM analytics_cache WHERE user_id=%s", (user_id,))
            conn.commit()
        finally:
            cur.close()
            conn.close()
        return True
    except Exception:
        return False