import hashlib,secrets
from datetime import datetime
from database.db import connect
def _hash(p,s):return hashlib.pbkdf2_hmac('sha256',p.encode(),s.encode(),260000).hex()
def authenticate(username,password):
 with connect() as c:r=c.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone()
 if not r or not secrets.compare_digest(_hash(password,r['salt']),r['password_hash']):return None
 return {'id':r['id'],'username':r['username'],'full_name':r['full_name'],'role':r['role']}
def create_user(name,username,password,role='user'):
 if not name or len(username)<3:return False,'Enter a name and username with at least 3 characters.'
 if len(password)<8:return False,'Password must be at least 8 characters.'
 salt=secrets.token_hex(16)
 try:
  with connect() as c:c.execute('INSERT INTO users(full_name,username,password_hash,salt,role,created_at) VALUES(?,?,?,?,?,?)',(name,username,_hash(password,salt),salt,role,datetime.now().isoformat(timespec='seconds')))
  return True,'Account created.'
 except Exception:return False,'Username already exists.'
