import os

from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

_client: Client | None = None


def connect() -> Client:
    """Create the Supabase client once and reuse it."""
    global _client

    if _client is None:
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_SERVICE_KEY")

        if not url or not key:
            raise RuntimeError(
                "SUPABASE_URL or SUPABASE_SERVICE_KEY missing. Check your .env file."
            )

        _client = create_client(url, key)

    return _client


def initialize_database():
    """Tables are created by schema.sql in Supabase. This only checks the connection."""
    try:
        connect().table("chats").select("id").limit(1).execute()
    except Exception as e:
        raise RuntimeError(
            "Could not reach the Supabase 'chats' table. "
            "Run schema.sql in the Supabase SQL Editor and check your .env keys. "
            f"Details: {e}"
        )


def create_chat():
    result = connect().table("chats").insert({"title": "New Chat"}).execute()
    return result.data[0]["id"]


def get_chats():
    result = (
        connect()
        .table("chats")
        .select("id, title")
        .order("id", desc=True)
        .execute()
    )
    return [(row["id"], row["title"]) for row in result.data]


def save_message(chat_id, role, content):
    connect().table("messages").insert(
        {"chat_id": chat_id, "role": role, "content": content}
    ).execute()


def get_messages(chat_id):
    result = (
        connect()
        .table("messages")
        .select("role, content")
        .eq("chat_id", chat_id)
        .order("id")
        .execute()
    )
    return [
        {"role": row["role"], "content": row["content"]}
        for row in result.data
    ]


def update_chat_title(chat_id, title):
    connect().table("chats").update({"title": title[:40]}).eq("id", chat_id).execute()
