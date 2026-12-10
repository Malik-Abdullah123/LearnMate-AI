import sqlite3
from pathlib import Path
DB_PATH = Path('data/chats.db')
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute('''CREATE TABLE IF NOT EXISTS chats (id TEXT PRIMARY KEY, title TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
        con.execute('''CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
def create_chat(chat_id, title):
    with sqlite3.connect(DB_PATH) as con: con.execute('INSERT INTO chats(id,title) VALUES(?,?)', (chat_id,title))
def add_message(chat_id, role, content):
    with sqlite3.connect(DB_PATH) as con: con.execute('INSERT INTO messages(chat_id,role,content) VALUES(?,?,?)',(chat_id,role,content))
def list_chats():
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory=sqlite3.Row
        return [dict(r) for r in con.execute('SELECT * FROM chats ORDER BY created_at DESC')]
def get_messages(chat_id):
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory=sqlite3.Row
        return [dict(r) for r in con.execute('SELECT role,content,created_at FROM messages WHERE chat_id=? ORDER BY id',(chat_id,))]
