import sqlite3, datetime, os

DB_PATH = "technobot.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS workers (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT,
            language TEXT DEFAULT 'en',
            face_encoding BLOB,
            registered_at TEXT,
            last_seen TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            worker_id TEXT,
            issue_type TEXT,
            description TEXT,
            severity TEXT,
            steps_given TEXT,
            image_path TEXT,
            language TEXT DEFAULT 'en',
            status TEXT DEFAULT 'open',
            created_at TEXT,
            resolved_at TEXT,
            FOREIGN KEY(worker_id) REFERENCES workers(id)
        )
    """)
    # Seed some workers for demo
    workers = [
        ("W-001", "Raju Sharma", "Conveyor Dept.", "hi"),
        ("W-002", "Meena Patil", "Dye Section", "mr"),
        ("W-003", "Arjun Das", "Maintenance", "en"),
    ]
    for w in workers:
        c.execute("INSERT OR IGNORE INTO workers (id,name,department,language,registered_at) VALUES (?,?,?,?,?)",
                  (*w, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()

def log_issue(worker_id, issue_type, description, severity, steps, image_path=None, language='en'):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""INSERT INTO issues 
                 (worker_id,issue_type,description,severity,steps_given,image_path,language,created_at)
                 VALUES (?,?,?,?,?,?,?,?)""",
              (worker_id, issue_type, description, severity, steps, image_path, language,
               datetime.datetime.now().isoformat()))
    issue_id = c.lastrowid
    conn.commit()
    conn.close()
    return issue_id

def get_all_issues():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""SELECT i.id, w.name, i.issue_type, i.description, i.severity, i.status, i.created_at
                 FROM issues i LEFT JOIN workers w ON i.worker_id=w.id
                 ORDER BY i.created_at DESC LIMIT 20""")
    rows = c.fetchall()
    conn.close()
    return rows

def get_all_workers():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, department, language, last_seen FROM workers")
    rows = c.fetchall()
    conn.close()
    return rows

def update_worker_seen(worker_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE workers SET last_seen=? WHERE id=?",
              (datetime.datetime.now().isoformat(), worker_id))
    conn.commit()
    conn.close()

def resolve_issue(issue_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE issues SET status='resolved', resolved_at=? WHERE id=?",
              (datetime.datetime.now().isoformat(), issue_id))
    conn.commit()
    conn.close()