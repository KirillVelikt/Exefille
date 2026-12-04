import json
import sqlite3
import uuid
from datetime import datetime, timezone
from .config import DATA, ensure

def db():
    ensure()
    connection = sqlite3.connect(DATA / "exefille_ai.sqlite3")
    connection.row_factory = sqlite3.Row
    return connection

def now():
    return datetime.now(timezone.utc).isoformat()

def init():
    with db() as connection:
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS chats(id TEXT PRIMARY KEY,title TEXT,updated TEXT);
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY,chat TEXT,role TEXT,content TEXT,created TEXT);
        CREATE TABLE IF NOT EXISTS memories(id INTEGER PRIMARY KEY,content TEXT,created TEXT);
        CREATE TABLE IF NOT EXISTS knowledge(id INTEGER PRIMARY KEY,filename TEXT,content TEXT,created TEXT);
        CREATE TABLE IF NOT EXISTS lessons(id INTEGER PRIMARY KEY,title TEXT,steps TEXT,analysis TEXT,created TEXT);
        """)

def new_chat(title="Новый чат"):
    chat_id=str(uuid.uuid4())
    with db() as connection: connection.execute("INSERT INTO chats VALUES(?,?,?)",(chat_id,title[:80],now()))
    return chat_id

def chats():
    with db() as connection: return [dict(row) for row in connection.execute("SELECT * FROM chats ORDER BY updated DESC LIMIT 100")]

def add_message(chat_id,role,content):
    with db() as connection:
        connection.execute("INSERT INTO messages(chat,role,content,created) VALUES(?,?,?,?)",(chat_id,role,content,now()))
        connection.execute("UPDATE chats SET updated=? WHERE id=?",(now(),chat_id))

def messages(chat_id):
    with db() as connection: return [dict(row) for row in connection.execute("SELECT role,content,created FROM messages WHERE chat=? ORDER BY id",(chat_id,))]

def memories():
    with db() as connection: return [dict(row) for row in connection.execute("SELECT * FROM memories ORDER BY id DESC")]

def add_memory(content):
    with db() as connection: return connection.execute("INSERT INTO memories(content,created) VALUES(?,?)",(content,now())).lastrowid

def del_memory(memory_id):
    with db() as connection: connection.execute("DELETE FROM memories WHERE id=?",(memory_id,))

def add_doc(filename,content):
    with db() as connection: return connection.execute("INSERT INTO knowledge(filename,content,created) VALUES(?,?,?)",(filename,content,now())).lastrowid

def docs():
    with db() as connection: return [dict(row) for row in connection.execute("SELECT id,filename,created FROM knowledge ORDER BY id DESC")]

def context(query):
    terms=[word.lower() for word in query.split() if len(word)>2]
    with db() as connection: rows=[dict(row) for row in connection.execute("SELECT filename,content FROM knowledge")]
    hits=[row for row in rows if any(term in (row["filename"]+" "+row["content"]).lower() for term in terms)]
    return "\n\n".join(f'[{row["filename"]}]\n{row["content"][:3000]}' for row in hits[:5])

def save_lesson(title,steps,analysis=""):
    with db() as connection:
        return connection.execute("INSERT INTO lessons(title,steps,analysis,created) VALUES(?,?,?,?)",
            (title[:100],json.dumps(steps,ensure_ascii=False),analysis,now())).lastrowid

def lessons():
    with db() as connection:
        return [dict(row) for row in connection.execute("SELECT id,title,steps,analysis,created FROM lessons ORDER BY id DESC")]

def lesson(lesson_id):
    with db() as connection:
        row=connection.execute("SELECT * FROM lessons WHERE id=?",(lesson_id,)).fetchone()
        return dict(row) if row else None

def update_lesson_analysis(lesson_id,analysis):
    with db() as connection: connection.execute("UPDATE lessons SET analysis=? WHERE id=?",(analysis,lesson_id))

def delete_lesson(lesson_id):
    with db() as connection: connection.execute("DELETE FROM lessons WHERE id=?",(lesson_id,))
