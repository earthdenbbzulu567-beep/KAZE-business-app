"""Node 4 fix — thread-agnostic connection pool.

psycopg2's ThreadedConnectionPool keys connections by thread id. If getconn
is called in one thread and putconn in another, putconn raises "trying to put
unkeyed connection" and the connection is closed instead of returned.

SimplePool has no thread tracking — just a lock-protected list. getconn pops
an idle connection or creates one; putconn pushes it back, or closes if the
pool is full.
"""
import threading


class SimplePool:
    def __init__(self, factory, maxsize=20):
        self._lock = threading.Lock()
        self._pool = []
        self._maxsize = maxsize
        self._factory = factory

    def getconn(self):
        with self._lock:
            if self._pool:
                return self._pool.pop()
        return self._factory()

    def putconn(self, conn, close=False):
        if conn is None:
            return
        try:
            if close or getattr(conn, 'closed', 1):
                try:
                    conn.close()
                except Exception:
                    pass
                return
            with self._lock:
                if len(self._pool) < self._maxsize:
                    self._pool.append(conn)
                    return
            try:
                conn.close()
            except Exception:
                pass
        except Exception:
            try:
                conn.close()
            except Exception:
                pass