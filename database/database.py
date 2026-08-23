import sqlite3
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import config


class Database:
    """SQLite Database handler for JARVIS Assistant."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = str(db_path or config.DATABASE_PATH)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Returns a connection to the SQLite database."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Creates tables if they do not exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Command History Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS command_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    query TEXT NOT NULL,
                    response TEXT NOT NULL,
                    status TEXT DEFAULT 'success'
                )
            """)

            # User Settings Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)

            # Custom Commands Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS custom_commands (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trigger TEXT UNIQUE NOT NULL,
                    response TEXT NOT NULL,
                    category TEXT DEFAULT 'custom'
                )
            """)

            conn.commit()

    def log_command(self, query: str, response: str, status: str = "success") -> None:
        """Logs a processed command and its response to the database."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO command_history (query, response, status) VALUES (?, ?, ?)",
                    (query, response, status)
                )
                conn.commit()
        except Exception as e:
            print(f"[DB Error] Failed to log command: {e}")

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieves recent command history records."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, timestamp, query, response, status FROM command_history ORDER BY id DESC LIMIT ?",
                    (limit,)
                )
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"[DB Error] Failed to fetch history: {e}")
            return []

    def clear_history(self) -> bool:
        """Clears all command history records."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM command_history")
                conn.commit()
                return True
        except Exception as e:
            print(f"[DB Error] Failed to clear history: {e}")
            return False

    def set_setting(self, key: str, value: str) -> None:
        """Saves or updates a user setting key-value pair."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO user_settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value))
            )
            conn.commit()

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Retrieves a user setting value by key."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM user_settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row["value"] if row else default

    def add_custom_command(self, trigger: str, response: str, category: str = "custom") -> bool:
        """Adds a custom user trigger and response."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO custom_commands (trigger, response, category) VALUES (?, ?, ?) "
                    "ON CONFLICT(trigger) DO UPDATE SET response=excluded.response, category=excluded.category",
                    (trigger.lower().strip(), response, category)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"[DB Error] Failed to add custom command: {e}")
            return False

    def get_custom_commands(self) -> List[Dict[str, Any]]:
        """Retrieves all custom user-defined commands."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, trigger, response, category FROM custom_commands")
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"[DB Error] Failed to get custom commands: {e}")
            return []
