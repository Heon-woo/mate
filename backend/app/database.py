import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from .core.config import settings


DATA_DIR = settings.data_dir
DATABASE_PATH = DATA_DIR / "kpi_align.db"
UPLOAD_DIR = DATA_DIR / "uploads"


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                level INTEGER NOT NULL,
                parent_id INTEGER REFERENCES groups(id)
            );

            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                group_id INTEGER NOT NULL REFERENCES groups(id),
                description TEXT NOT NULL,
                lead TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS kpis (
                id INTEGER PRIMARY KEY,
                owner_type TEXT NOT NULL CHECK(owner_type IN ('group', 'team')),
                owner_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                owner_name TEXT NOT NULL,
                owner_email TEXT NOT NULL DEFAULT '',
                progress INTEGER NOT NULL CHECK(progress BETWEEN 0 AND 100),
                status TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS kpi_links (
                child_kpi_id INTEGER NOT NULL REFERENCES kpis(id),
                parent_kpi_id INTEGER NOT NULL REFERENCES kpis(id),
                PRIMARY KEY (child_kpi_id, parent_kpi_id)
            );

            CREATE TABLE IF NOT EXISTS weekly_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                team_id INTEGER NOT NULL REFERENCES teams(id),
                week_label TEXT NOT NULL,
                summary TEXT NOT NULL,
                source_text TEXT NOT NULL,
                file_name TEXT,
                uploaded_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                role TEXT NOT NULL CHECK(role IN ('admin', 'viewer')),
                group_path TEXT NOT NULL,
                initials TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                source TEXT NOT NULL DEFAULT 'company_sso',
                first_seen_at TEXT,
                last_seen_at TEXT,
                workspace_role TEXT NOT NULL DEFAULT 'member',
                managed_team_id INTEGER REFERENCES teams(id),
                managed_group_id INTEGER REFERENCES groups(id)
            );

            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                action TEXT NOT NULL,
                detail TEXT NOT NULL,
                occurred_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_activity_logs_occurred_at
            ON activity_logs (occurred_at);

            CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id
            ON activity_logs (user_id);

            CREATE TABLE IF NOT EXISTS schema_migrations (
                name TEXT PRIMARY KEY,
                applied_at TEXT NOT NULL
            );
            """
        )

        # SQLite CREATE TABLE IF NOT EXISTS does not add columns to an existing MVP DB.
        existing_kpi_columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(kpis)")
        }
        if "owner_email" not in existing_kpi_columns:
            connection.execute(
                "ALTER TABLE kpis ADD COLUMN owner_email TEXT NOT NULL DEFAULT ''"
            )

        existing_user_columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(users)")
        }
        if "source" not in existing_user_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN source TEXT NOT NULL DEFAULT 'company_sso'"
            )
        if "first_seen_at" not in existing_user_columns:
            connection.execute("ALTER TABLE users ADD COLUMN first_seen_at TEXT")
        if "last_seen_at" not in existing_user_columns:
            connection.execute("ALTER TABLE users ADD COLUMN last_seen_at TEXT")
        if "workspace_role" not in existing_user_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN workspace_role TEXT NOT NULL DEFAULT 'member'"
            )
        if "managed_team_id" not in existing_user_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN managed_team_id INTEGER REFERENCES teams(id)"
            )
        if "managed_group_id" not in existing_user_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN managed_group_id INTEGER REFERENCES groups(id)"
            )
