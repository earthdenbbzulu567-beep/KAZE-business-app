"""KAZE Node 4 — job queue helpers. Database-backed queue in Postgres."""
import json


def ensure_job_table(get_db):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS job_queue (
                id SERIAL PRIMARY KEY,
                user_id INTEGER,
                job_type TEXT NOT NULL,
                payload TEXT,
                status TEXT NOT NULL DEFAULT 'queued',
                attempts INTEGER DEFAULT 0,
                max_attempts INTEGER DEFAULT 3,
                error TEXT,
                result TEXT,
                priority INTEGER DEFAULT 100,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                started_at TIMESTAMP,
                finished_at TIMESTAMP
            )
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_job_queue_status ON job_queue (status, priority, id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_job_queue_user ON job_queue (user_id, created_at DESC)")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def enqueue_job(get_db, job_type, payload, user_id, priority=100, max_attempts=3):
    ensure_job_table(get_db)
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO job_queue (user_id, job_type, payload, priority, max_attempts) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (user_id, job_type, json.dumps(payload or {}), priority, max_attempts)
        )
        job_id = cur.fetchone()['id']
        conn.commit()
        return job_id
    finally:
        cur.close()
        conn.close()


def get_job(get_db, job_id, user_id=None):
    conn = get_db()
    cur = conn.cursor()
    try:
        if user_id is not None:
            cur.execute("SELECT * FROM job_queue WHERE id=%s AND user_id=%s", (job_id, user_id))
        else:
            cur.execute("SELECT * FROM job_queue WHERE id=%s", (job_id,))
        return cur.fetchone()
    finally:
        cur.close()
        conn.close()


def list_jobs(get_db, user_id, limit=50):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT * FROM job_queue WHERE user_id=%s ORDER BY id DESC LIMIT %s",
            (user_id, limit)
        )
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def claim_next_job(get_db):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, user_id, job_type, payload, attempts, max_attempts
            FROM job_queue
            WHERE status = 'queued' AND attempts < max_attempts
            ORDER BY priority ASC, id ASC
            LIMIT 1
            FOR UPDATE SKIP LOCKED
        """)
        row = cur.fetchone()
        if not row:
            conn.commit()
            return None
        cur.execute(
            "UPDATE job_queue SET status='running', started_at=NOW(), attempts=attempts+1 WHERE id=%s",
            (row['id'],)
        )
        conn.commit()
        return dict(row)
    finally:
        cur.close()
        conn.close()


def complete_job(get_db, job_id, result):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE job_queue SET status='done', finished_at=NOW(), result=%s WHERE id=%s",
            (json.dumps(result or {}), job_id)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()


def fail_job(get_db, job_id, error):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE job_queue
            SET status = CASE WHEN attempts >= max_attempts THEN 'failed' ELSE 'queued' END,
                error = %s,
                finished_at = CASE WHEN attempts >= max_attempts THEN NOW() ELSE NULL END
            WHERE id=%s
            RETURNING status, attempts, max_attempts
        """, (str(error)[:500], job_id))
        row = cur.fetchone()
        conn.commit()
        return dict(row) if row else None
    finally:
        cur.close()
        conn.close()