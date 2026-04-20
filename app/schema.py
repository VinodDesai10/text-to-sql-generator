from app.db import get_connection


def extract_schema_snapshot() -> str:
    lines: list[str] = []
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
            lines.append(f"TABLE {table_name}")

            columns = connection.execute(f"PRAGMA table_info({table_name})").fetchall()
            for column in columns:
                nullability = "NOT NULL" if column["notnull"] else "NULLABLE"
                pk_marker = " PRIMARY KEY" if column["pk"] else ""
                lines.append(
                    f"  - {column['name']} {column['type']} {nullability}{pk_marker}"
                )

            foreign_keys = connection.execute(
                f"PRAGMA foreign_key_list({table_name})"
            ).fetchall()
            for foreign_key in foreign_keys:
                lines.append(
                    "  - FOREIGN KEY "
                    f"({foreign_key['from']}) REFERENCES {foreign_key['table']}({foreign_key['to']})"
                )
            lines.append("")

    return "\n".join(lines).strip()
