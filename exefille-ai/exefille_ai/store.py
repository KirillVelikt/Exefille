import sqlite3, uuid
from datetime import datetime,timezone
from .config import DATA,ensure
def db():
 ensure(); c=sqlite3.connect(DATA/'exefille_ai.sqlite3'); c.row_factory=sqlite3.Row; return c
def now(): return datetime.now(timezone.utc).isoformat()
def init():
 with db() as c: c.executescript('CREATE TABLE IF NOT EXISTS chats(id TEXT PRIMARY KEY,title TEXT,updated TEXT); CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY,chat TEXT,role TEXT,content TEXT,created TEXT); CREATE TABLE IF NOT EXISTS memories(id INTEGER PRIMARY KEY,content TEXT,created TEXT); CREATE TABLE IF NOT EXISTS knowledge(id INTEGER PRIMARY KEY,filename TEXT,content TEXT,created TEXT);')
def new_chat(title='Новый чат'):
 i=str(uuid.uuid4())
 with db() as c: c.execute('INSERT INTO chats VALUES(?,?,?)',(i,title,now()))
 return i
def chats():
 with db() as c: return [dict(x) for x in c.execute('SELECT * FROM chats ORDER BY updated DESC LIMIT 100')]
def add_message(i,r,t):
 with db() as c: c.execute('INSERT INTO messages(chat,role,content,created) VALUES(?,?,?,?)',(i,r,t,now())); c.execute('UPDATE chats SET updated=? WHERE id=?',(now(),i))
def messages(i):
 with db() as c: return [dict(x) for x in c.execute('SELECT role,content,created FROM messages WHERE chat=? ORDER BY id',(i,))]
def memories():
 with db() as c: return [dict(x) for x in c.execute('SELECT * FROM memories ORDER BY id DESC')]
def add_memory(t):
 with db() as c: return c.execute('INSERT INTO memories(content,created) VALUES(?,?)',(t,now())).lastrowid
def del_memory(i):
 with db() as c: c.execute('DELETE FROM memories WHERE id=?',(i,))
def add_doc(n,t):
 with db() as c: return c.execute('INSERT INTO knowledge(filename,content,created) VALUES(?,?,?)',(n,t,now())).lastrowid
def docs():
 with db() as c: return [dict(x) for x in c.execute('SELECT id,filename,created FROM knowledge ORDER BY id DESC')]
def context(q):
 terms=[x.lower() for x in q.split() if len(x)>2]
 with db() as c: rows=[dict(x) for x in c.execute('SELECT filename,content FROM knowledge')]
 hits=[r for r in rows if any(t in (r['filename']+' '+r['content']).lower() for t in terms)]
 return '\\n\\n'.join('['+r['filename']+']\\n'+r['content'][:3000] for r in hits[:4])
