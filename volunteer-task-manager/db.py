"""
SQLite database layer for Volunteer Task Manager bot.

This module centralizes all data access. It exposes helper functions to
initialize the database and to create, update, and fetch tasks.

Schema: tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('active','claimed','completed')),
    claimed_by_id TEXT,          -- Discord User ID as string
    claimed_by_name TEXT,        -- Discord username#discriminator or display name
    created_at TEXT NOT NULL,    -- ISO 8601 UTC timestamp
    updated_at TEXT NOT NULL,    -- ISO 8601 UTC timestamp
    completed_at TEXT            -- ISO 8601 UTC timestamp (nullable)
)
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable, List, Optional, Tuple


DATABASE_FILE = "volunteer_tasks.db"


def _utcnow_iso() -> str:
    """Return current UTC time as ISO 8601 string with seconds precision."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_connection(db_path: str = DATABASE_FILE) -> sqlite3.Connection:
    """Create a SQLite connection with sensible pragmas for a small bot.

    - Enables WAL mode for better concurrency.
    - Enforces foreign keys (not used now but good default).
    - Returns rows as dict-like via row_factory.
    """
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create tables if they do not exist."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('active','claimed','completed')),
            claimed_by_id TEXT,
            claimed_by_name TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            completed_at TEXT
        );
        """
    )
    conn.commit()


@dataclass
class Task:
    id: int
    description: str
    status: str
    claimed_by_id: Optional[str]
    claimed_by_name: Optional[str]
    created_at: str
    updated_at: str
    completed_at: Optional[str]

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Task":
        return cls(
            id=row["id"],
            description=row["description"],
            status=row["status"],
            claimed_by_id=row["claimed_by_id"],
            claimed_by_name=row["claimed_by_name"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            completed_at=row["completed_at"],
        )


def add_task(conn: sqlite3.Connection, description: str) -> Task:
    """Insert a new task with status 'active'."""
    now = _utcnow_iso()
    cur = conn.execute(
        """
        INSERT INTO tasks (description, status, created_at, updated_at)
        VALUES (?, 'active', ?, ?)
        """,
        (description, now, now),
    )
    conn.commit()
    return get_task(conn, cur.lastrowid)


def get_task(conn: sqlite3.Connection, task_id: int) -> Optional[Task]:
    cur = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cur.fetchone()
    return Task.from_row(row) if row else None


def list_tasks(conn: sqlite3.Connection) -> List[Task]:
    cur = conn.execute("SELECT * FROM tasks ORDER BY id ASC")
    return [Task.from_row(r) for r in cur.fetchall()]


def claim_task(
    conn: sqlite3.Connection, task_id: int, user_id: str, user_name: str
) -> Optional[Task]:
    """Mark task as claimed by the given user if it's currently active.

    Returns the updated task, or None if task not found or not claimable.
    """
    now = _utcnow_iso()
    cur = conn.execute(
        """
        UPDATE tasks
        SET status = 'claimed',
            claimed_by_id = ?,
            claimed_by_name = ?,
            updated_at = ?
        WHERE id = ? AND status = 'active'
        """,
        (user_id, user_name, now, task_id),
    )
    if cur.rowcount == 0:
        return None
    conn.commit()
    return get_task(conn, task_id)


def unclaim_task(conn: sqlite3.Connection, task_id: int, user_id: str) -> Optional[Task]:
    """Release a claimed task back to active, only by the same user who claimed it."""
    now = _utcnow_iso()
    cur = conn.execute(
        """
        UPDATE tasks
        SET status = 'active',
            claimed_by_id = NULL,
            claimed_by_name = NULL,
            updated_at = ?
        WHERE id = ? AND status = 'claimed' AND claimed_by_id = ?
        """,
        (now, task_id, user_id),
    )
    if cur.rowcount == 0:
        return None
    conn.commit()
    return get_task(conn, task_id)


def complete_task(conn: sqlite3.Connection, task_id: int, user_id: str) -> Optional[Task]:
    """Mark a task as completed by the same user who claimed it.

    A task must be in 'claimed' status and claimed_by_id must match user_id.
    """
    now = _utcnow_iso()
    cur = conn.execute(
        """
        UPDATE tasks
        SET status = 'completed',
            updated_at = ?,
            completed_at = ?
        WHERE id = ? AND status = 'claimed' AND claimed_by_id = ?
        """,
        (now, now, task_id, user_id),
    )
    if cur.rowcount == 0:
        return None
    conn.commit()
    return get_task(conn, task_id)


def reset_database(conn: sqlite3.Connection) -> None:
    """Dangerous helper to wipe all tasks (useful in development/testing)."""
    conn.execute("DELETE FROM tasks")
    conn.commit()


__all__ = [
    "DATABASE_FILE",
    "Task",
    "get_connection",
    "init_db",
    "add_task",
    "get_task",
    "list_tasks",
    "claim_task",
    "unclaim_task",
    "complete_task",
    "reset_database",
]

