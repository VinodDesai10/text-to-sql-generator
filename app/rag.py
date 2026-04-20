from __future__ import annotations

import re
from dataclasses import dataclass

from app.db import get_connection


@dataclass
class ContextChunk:
    table_name: str
    content: str
    score: int = 0


TABLE_DESCRIPTIONS: dict[str, str] = {
    "students": (
        "Stores student master data. Use this table when the question asks about "
        "student names, departments, academic year, or student identity."
    ),
    "instructors": (
        "Stores instructor details. Use this table for teacher names and their departments."
    ),
    "courses": (
        "Stores course catalog information including title, department, credits, "
        "and the instructor responsible for the course."
    ),
    "enrollments": (
        "Stores student-course registration records and obtained marks for a semester. "
        "Use this table for joins between students and courses, and for grades or marks."
    ),
}


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z_]+", text.lower()))


def build_context_chunks() -> list[ContextChunk]:
    chunks: list[ContextChunk] = []
    with get_connection() as connection:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        for table_row in tables:
            table_name = table_row["name"]
            columns = connection.execute(f"PRAGMA table_info({table_name})").fetchall()
            foreign_keys = connection.execute(
                f"PRAGMA foreign_key_list({table_name})"
            ).fetchall()

            column_names = ", ".join(column["name"] for column in columns)
            foreign_key_text = ", ".join(
                f"{fk['from']} -> {fk['table']}.{fk['to']}" for fk in foreign_keys
            )
            if not foreign_key_text:
                foreign_key_text = "none"

            description = TABLE_DESCRIPTIONS.get(
                table_name,
                f"Contains data for the {table_name} table in the database.",
            )
            content = (
                f"TABLE: {table_name}\n"
                f"DESCRIPTION: {description}\n"
                f"COLUMNS: {column_names}\n"
                f"FOREIGN KEYS: {foreign_key_text}"
            )
            chunks.append(ContextChunk(table_name=table_name, content=content))

    return chunks


def retrieve_relevant_context(question: str, top_k: int = 3) -> str:
    question_tokens = _tokenize(question)
    ranked_chunks: list[ContextChunk] = []

    for chunk in build_context_chunks():
        table_tokens = _tokenize(chunk.table_name)
        content_tokens = _tokenize(chunk.content)
        overlap = len(question_tokens & content_tokens)

        # Weight direct table-name hits more strongly so "students" or "courses"
        # mentioned in the question rank near the top.
        table_name_bonus = 2 * len(question_tokens & table_tokens)
        chunk.score = overlap + table_name_bonus
        ranked_chunks.append(chunk)

    ranked_chunks.sort(key=lambda item: (-item.score, item.table_name))
    selected = [chunk.content for chunk in ranked_chunks[:top_k]]
    return "\n\n".join(selected).strip()
