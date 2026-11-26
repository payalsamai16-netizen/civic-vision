import sqlite3,hashlib,secrets
from datetime import datetime
from config import DB_PATH,DATA_DIR,DEPARTMENTS
from services.synthetic_data import generate_dataset
def connect():
 DATA_DIR.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB_PATH,timeout=20,check_same_thread=False); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def init_db():
 with connect() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,full_name TEXT NOT NULL,username TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,salt TEXT NOT NULL,role TEXT NOT NULL,created_at TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS departments(id INTEGER PRIMARY KEY,name TEXT UNIQUE NOT NULL);
  CREATE TABLE IF NOT EXISTS complaints(id INTEGER PRIMARY KEY,complaint_code TEXT UNIQUE NOT NULL,user_id INTEGER,title TEXT NOT NULL,description TEXT NOT NULL,category TEXT NOT NULL,predicted_category TEXT,confidence REAL,ward TEXT NOT NULL,location TEXT NOT NULL,complaint_date TEXT NOT NULL,severity INTEGER NOT NULL,safety_risk INTEGER NOT NULL,status TEXT NOT NULL,priority TEXT NOT NULL,priority_score INTEGER NOT NULL,priority_reason TEXT NOT NULL,department_id INTEGER,resolution_notes TEXT,image_path TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,resolved_at TEXT,FOREIGN KEY(user_id) REFERENCES users(id),FOREIGN KEY(department_id) REFERENCES departments(id));
  CREATE TABLE IF NOT EXISTS complaint_history(id INTEGER PRIMARY KEY,complaint_id INTEGER NOT NULL,old_status TEXT,new_status TEXT NOT NULL,note TEXT,changed_by INTEGER,changed_at TEXT NOT NULL,FOREIGN KEY(complaint_id) REFERENCES complaints(id));
  CREATE TABLE IF NOT EXISTS emerging_issues(id INTEGER PRIMARY KEY,issue_key TEXT NOT NULL,category TEXT NOT NULL,ward TEXT NOT NULL,current_count INTEGER NOT NULL,baseline_count INTEGER NOT NULL,window_start TEXT NOT NULL,window_end TEXT NOT NULL,explanation TEXT NOT NULL,alert_status TEXT NOT NULL DEFAULT 'Open',created_at TEXT NOT NULL,UNIQUE(issue_key,window_start,window_end));''')
  for d in DEPARTMENTS:c.execute('INSERT OR IGNORE INTO departments(name) VALUES(?)',(d,))
  if not c.execute("SELECT id FROM users WHERE username='admin'").fetchone():
   salt=secrets.token_hex(16); h=hashlib.pbkdf2_hmac('sha256',b'Admin@123',salt.encode(),260000).hex(); c.execute('INSERT INTO users(full_name,username,password_hash,salt,role,created_at) VALUES(?,?,?,?,?,?)',('Demo Administrator','admin',h,salt,'admin',datetime.now().isoformat(timespec='seconds')))
def seed_if_empty():
 with connect() as c:
  if c.execute('SELECT COUNT(*) FROM complaints').fetchone()[0]:return
  df=generate_dataset(); deps={x['name']:x['id'] for x in c.execute('SELECT id,name FROM departments').fetchall()}; now=datetime.now().isoformat(timespec='seconds')
  for _,r in df.iterrows():
   resolved=f"{r['resolved_at']}T12:00:00" if r['resolved_at'] else None; created=f"{r['date']}T12:00:00"
   c.execute('''INSERT INTO complaints(complaint_code,title,description,category,predicted_category,confidence,ward,location,complaint_date,severity,safety_risk,status,priority,priority_score,priority_reason,department_id,resolution_notes,created_at,updated_at,resolved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',(f"CV-{r['complaint_id']:06d}",r['title'],r['description'],r['category'],r['category'],.75,r['ward'],r['location'],r['date'],r['severity'],r['safety_risk'],r['status'],r['priority'],r['priority_score'],r['priority_reason'],deps.get(r['department']),r['resolution_notes'],created,now,resolved))
def rows(q,p=()):
 with connect() as c:return [dict(x) for x in c.execute(q,p).fetchall()]
def execute(q,p=()):
 with connect() as c:return c.execute(q,p).lastrowid
