import sqlite3
import os

DB_FILE = "taggerbot.db"


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT,
            plan        TEXT DEFAULT 'free',  -- free | pro
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS channels (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER,
            channel_id  TEXT UNIQUE,
            channel_name TEXT,
            username    TEXT,
            enabled     INTEGER DEFAULT 1,
            mode        TEXT DEFAULT 'footer',  -- header | footer | both
            header      TEXT DEFAULT '',
            footer      TEXT DEFAULT '',
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
    """
    )

    conn.commit()
    conn.close()


# ── User ──────────────────────────────────────────────────────


def upsert_user(user_id, username):
    conn = get_conn()
    conn.execute(
        """
        INSERT INTO users (user_id, username)
        VALUES (?, ?)
        ON CONFLICT(user_id) DO UPDATE SET username=excluded.username
    """,
        (user_id, username),
    )
    conn.commit()
    conn.close()


def get_user(user_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    return row


# ── Channels ──────────────────────────────────────────────────


def add_channel(user_id, channel_id, channel_name, username):
    conn = get_conn()
    try:
        conn.execute(
            """
            INSERT INTO channels (user_id, channel_id, channel_name, username)
            VALUES (?, ?, ?, ?)
        """,
            (user_id, str(channel_id), channel_name, username),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # already exists
    finally:
        conn.close()


def get_user_channels(user_id):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM channels WHERE user_id=?", (user_id,)).fetchall()
    conn.close()
    return rows


def get_channel_by_id(channel_id):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM channels WHERE channel_id=?", (str(channel_id),)
    ).fetchone()
    conn.close()
    return row


def update_channel_field(channel_id, field, value):
    conn = get_conn()
    conn.execute(
        f"UPDATE channels SET {field}=? WHERE channel_id=?", (value, str(channel_id))
    )
    conn.commit()
    conn.close()


def remove_channel(user_id, channel_id):
    conn = get_conn()
    conn.execute(
        "DELETE FROM channels WHERE user_id=? AND channel_id=?",
        (user_id, str(channel_id)),
    )
    conn.commit()
    conn.close()


def get_active_selection(user_id):
    # Store active selection in memory (simple dict, resets on restart)
    return _selections.get(user_id)


def set_active_selection(user_id, channel_id):
    _selections[user_id] = channel_id


_selections = {}  # user_id -> channel_id
