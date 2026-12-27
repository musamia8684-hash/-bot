import os
import aiosqlite
from config import settings

_db = None


async def init_db():
    global _db
    folder = os.path.dirname(settings.DATABASE_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)
    _db = await aiosqlite.connect(settings.DATABASE_PATH)
    _db.row_factory = aiosqlite.Row
    await _db.execute("PRAGMA journal_mode=WAL")
    await _db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            last_seen TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    await _db.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    await _db.commit()


async def close_db():
    global _db
    if _db:
        await _db.close()
        _db = None


def db():
    if _db is None:
        raise RuntimeError("Database is not initialized")
    return _db


async def upsert_user(user_id: int, username: str | None, first_name: str | None):
    await db().execute("""
        INSERT INTO users(user_id, username, first_name)
        VALUES(?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
          username=excluded.username,
          first_name=excluded.first_name,
          last_seen=CURRENT_TIMESTAMP
    """, (user_id, username, first_name))
    await db().commit()


async def add_message(user_id: int, role: str, content: str):
    await db().execute(
        "INSERT INTO messages(user_id, role, content) VALUES(?, ?, ?)",
        (user_id, role, content),
    )
    await db().commit()


async def get_history(user_id: int, limit: int):
    cursor = await db().execute(
        "SELECT role, content FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    )
    rows = await cursor.fetchall()
    return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]


async def clear_history(user_id: int):
    await db().execute("DELETE FROM messages WHERE user_id=?", (user_id,))
    await db().commit()


async def stats():
    cur = await db().execute("SELECT COUNT(*) AS n FROM users")
    users = (await cur.fetchone())["n"]
    cur = await db().execute("SELECT COUNT(*) AS n FROM messages")
    messages = (await cur.fetchone())["n"]
    return users, messages


async def all_user_ids():
    cur = await db().execute("SELECT user_id FROM users")
    return [row["user_id"] for row in await cur.fetchall()]
