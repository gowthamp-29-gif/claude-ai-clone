"""One-time import of your old chat_history.db (SQLite) into Supabase.
Run after schema.sql:  python migrate_to_supabase.py
"""
import sqlite3

from database import connect

BATCH = 200

src = sqlite3.connect("chat_history.db")
sb = connect()

chats = [{"id": i, "title": t or "New Chat"} for i, t in src.execute("SELECT id, title FROM chats")]
messages = [
    {"id": i, "chat_id": c, "role": r, "content": ct or ""}
    for i, c, r, ct in src.execute("SELECT id, chat_id, role, content FROM messages")
]

for i in range(0, len(chats), BATCH):
    sb.table("chats").upsert(chats[i:i + BATCH]).execute()

for i in range(0, len(messages), BATCH):
    sb.table("messages").upsert(messages[i:i + BATCH]).execute()

print(f"Imported {len(chats)} chats and {len(messages)} messages.")
print("Now run the two setval(...) lines at the bottom of schema.sql in the SQL Editor.")
