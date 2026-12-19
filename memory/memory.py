import os
import sqlite3

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

DB = Path(
    os.getenv(
        "MEMORY_DB_PATH",
        str(ROOT / "memory.sqlite3")
    )
)


def connect():

    con = sqlite3.connect(
        DB,
        timeout=20
    )

    con.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    return con


def add_message(user_id, role, content):

    if role not in ("user", "assistant"):
        return False

    if not content.strip():
        return False

    with connect() as con:

        con.execute(
            """
            INSERT INTO messages
            (user_id, role, content)
            VALUES (?, ?, ?)
            """,
            (
                str(user_id),
                role,
                content[-20000:]
            )
        )

        con.execute(
            """
            DELETE FROM messages
            WHERE user_id = ?
            AND id NOT IN (
                SELECT id
                FROM messages
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT 100
            )
            """,
            (
                str(user_id),
                str(user_id)
            )
        )

    return True


def get_history(user_id, limit=20):

    with connect() as con:

        rows = con.execute(
            """
            SELECT role, content
            FROM messages
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (
                str(user_id),
                int(limit)
            )
        ).fetchall()

    return [
        {
            "role": role,
            "content": content
        }
        for role, content in reversed(rows)
    ]


def clear_memory(user_id):

    with connect() as con:

        con.execute(
            "DELETE FROM messages WHERE user_id = ?",
            (str(user_id),)
        )

    return True
