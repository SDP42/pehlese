"""SQLite storage. Every event is chained to the one before it, so edits to history are detectable."""
import sqlite3, json, hashlib, datetime, threading
class Store:
    def __init__(s, path):
        s.db = sqlite3.connect(path, check_same_thread=False); s.lock = threading.RLock()
        s.db.executescript("""CREATE TABLE IF NOT EXISTS journey(id INTEGER PRIMARY KEY CHECK(id=1), state TEXT NOT NULL, version INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS event(id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, detail TEXT NOT NULL, prev TEXT NOT NULL, hash TEXT NOT NULL);""")
    def load(s):
        with s.lock: r = s.db.execute('SELECT state,version FROM journey').fetchone()
        return (json.loads(r[0]), r[1]) if r else (None, 0)
    @staticmethod
    def _h(prev, at, actor, action, detail): return hashlib.sha256('|'.join([prev, at, actor, action, detail]).encode()).hexdigest()
    def save(s, state, actor, action, detail):
        with s.lock, s.db:
            v = s.load()[1]+1; s.db.execute('INSERT OR REPLACE INTO journey VALUES(1,?,?)', (json.dumps(state, ensure_ascii=False), v))
            p = s.db.execute('SELECT hash FROM event ORDER BY id DESC LIMIT 1').fetchone(); p = p[0] if p else '0'*64
            at = datetime.datetime.now().isoformat(timespec='seconds')
            s.db.execute('INSERT INTO event(at,actor,action,detail,prev,hash) VALUES(?,?,?,?,?,?)', (at, actor, action, detail, p, s._h(p, at, actor, action, detail)))
        return v
    def clear(s):
        with s.lock, s.db: s.db.execute('DELETE FROM event'); s.db.execute('DELETE FROM journey')
    def events(s, n=40):
        with s.lock: return [dict(zip(('id', 'at', 'actor', 'action', 'detail', 'hash'), r)) for r in s.db.execute('SELECT id,at,actor,action,detail,hash FROM event ORDER BY id DESC LIMIT ?', (n,))]
    def verify(s):
        p = '0'*64
        with s.lock: rows = s.db.execute('SELECT at,actor,action,detail,prev,hash FROM event ORDER BY id').fetchall()
        for at, ac, an, d, pv, h in rows:
            if pv != p or s._h(p, at, ac, an, d) != h: return False
            p = h
        return True
