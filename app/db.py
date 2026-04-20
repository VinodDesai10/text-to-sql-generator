from pathlib import Path
import sqlite3

from app.config import settings
from app.sample_data import SEED_DATA_SQL, UNIVERSITY_SCHEMA_SQL


def get_connection() -> sqlite3.Connection:
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.database_path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(UNIVERSITY_SCHEMA_SQL)
        for statement in SEED_DATA_SQL:
            connection.executescript(statement)
        connection.commit()


def run_query(sql: str) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(sql).fetchall()
        return [dict(row) for row in rows]


def database_exists() -> bool:
    return Path(settings.database_path).exists()
