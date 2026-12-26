"""KAZE Node 4 — background worker. Polls job_queue and executes handlers."""
import json
import time
import threading
from pathlib import Path

EXPORTS_DIR = Path("exports")


def _run_loop(get_db, logger, handlers):
    logger.info("🔧 KAZE Worker started — polling job_queue every 3s")
    while True:
        try:
            from kaze_jobs import claim_next_job
            job = claim_next_job(get_db)
            if job:
                _execute(job, get_db, logger, handlers)
        except Exception as exc:
            logger.exception("worker loop: %s", exc)
        time.sleep(5)


def _execute(job, get_db, logger, handlers):
    job_id = job['id']
    job_type = job['job_type']
    payload = job['payload']
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except Exception:
            payload = {}
    handler = handlers.get(job_type)
    if not handler:
        from kaze_jobs import fail_job
        fail_job(get_db, job_id, f"unknown job type: {job_type}")
        return
    logger.info("Job #%s starting: %s", job_id, job_type)
    try:
        result = handler(payload, job, get_db)
        from kaze_jobs import complete_job
        complete_job(get_db, job_id, result or {})
        logger.info("Job #%s done", job_id)
    except Exception as exc:
        logger.exception("Job #%s failed: %s", job_id, exc)
        from kaze_jobs import fail_job
        fail_job(get_db, job_id, str(exc))


def start_worker(get_db, logger, handlers):
    if getattr(start_worker, '_started', False):
        return
    from kaze_jobs import ensure_job_table
    try:
        ensure_job_table(get_db)
    except Exception as exc:
        logger.info("worker not started — DB unavailable (%s)", exc)
        return
    start_worker._started = True
    t = threading.Thread(target=_run_loop, args=(get_db, logger, handlers), daemon=True, name='kaze-worker')
    t.start()
    logger.info("✅ Worker thread launched")


# ─── handlers ─────────────────────────────────────────────

def handle_bulk_export_csv(payload, job, get_db):
    import csv
    entity = payload.get('entity', 'sales')
    user_id = job['user_id']
    out_dir = EXPORTS_DIR / str(user_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{entity}_{job['id']}.csv"

    conn = get_db()
    cur = conn.cursor()
    try:
        if entity == 'sales':
            cur.execute(
                "SELECT sale_date, customer_name, quantity_sold, selling_price_at_time, "
                "total_amount, profit, payment_method, sale_notes "
                "FROM sales WHERE user_id=%s ORDER BY id DESC LIMIT 20000",
                (user_id,)
            )
        elif entity == 'stock':
            cur.execute(
                "SELECT product_name, quantity, cost_price, selling_price, sku, category "
                "FROM stock WHERE user_id=%s ORDER BY product_name",
                (user_id,)
            )
        elif entity == 'customers':
            cur.execute(
                "SELECT name, email, phone, address, notes "
                "FROM customers WHERE user_id=%s ORDER BY name",
                (user_id,)
            )
        else:
            raise ValueError(f"unknown entity: {entity}")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    return {'path': str(out_path), 'filename': out_path.name, 'rows': len(rows), 'entity': entity}