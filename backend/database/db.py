
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")
load_dotenv()

DEFAULT_DATABASE_PATH = Path(__file__).resolve().parent / "hireflow.db"


def resolve_database_path():
    """Return an absolute SQLite path independent of the working directory."""
    configured_path = os.getenv("DATABASE_PATH", "").strip()
    if not configured_path:
        return DEFAULT_DATABASE_PATH

    path = Path(configured_path).expanduser()
    if not path.is_absolute():
        path = (BACKEND_DIR / path).resolve()
    return path


DATABASE_PATH = resolve_database_path()


def get_connection():
    db_path = resolve_database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            department TEXT,
            experience_level TEXT,
            required_skills TEXT,
            job_description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            skills TEXT,
            experience TEXT,
            resume_filename TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            job_id INTEGER,
            match_score REAL,
            evaluation_report TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (candidate_id) REFERENCES candidates(id),
            FOREIGN KEY (job_id) REFERENCES jobs(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            subject TEXT,
            body TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (candidate_id) REFERENCES candidates(id)
        )
    """)
    # Add new candidate columns without affecting existing records
    cursor.execute("PRAGMA table_info(candidates)")
    existing_columns = [
        column["name"] for column in cursor.fetchall()
    ]

    new_columns = {
        "phone": "TEXT",
        "education": "TEXT",
        "projects": "TEXT",
        "certifications": "TEXT",
        "qualifications": "TEXT",
        "primary_domain": "TEXT",
        "experience_level": "TEXT",
        "profile_completeness": "INTEGER"
    }

    for column_name, column_type in new_columns.items():
        if column_name not in existing_columns:
            cursor.execute(
                f"ALTER TABLE candidates ADD COLUMN {column_name} {column_type}"
            )
    connection.commit()
    connection.close()

    print("HireFlow AI database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
