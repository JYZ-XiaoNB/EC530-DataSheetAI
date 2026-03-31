from __future__ import annotations

import re
import sqlite3

from app.schema_manager import SchemaManager


class SQLValidationError(Exception):
    pass


class SQLValidator:
    FORBIDDEN_KEYWORDS = [
        "insert", "update", "delete", "drop", "alter",
        "create", "replace", "truncate", "attach", "pragma"
    ]

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.schema_manager = SchemaManager(conn)

    def validate(self, sql: str) -> None:
        cleaned = sql.strip().rstrip(";")
        lowered = cleaned.lower()

        if not lowered.startswith("select"):
            raise SQLValidationError("Only SELECT queries are allowed.")

        for keyword in self.FORBIDDEN_KEYWORDS:
            if re.search(rf"\b{keyword}\b", lowered):
                raise SQLValidationError(f"Forbidden keyword detected: {keyword}")

        table_name = self._extract_table_name(cleaned)
        if not table_name:
            raise SQLValidationError("Could not determine table name from query.")

        tables = self.schema_manager.list_tables()
        if table_name not in tables:
            raise SQLValidationError(f"Unknown table: {table_name}")

        self._validate_columns(cleaned, table_name)

    def _extract_table_name(self, sql: str) -> str | None:
        match = re.search(r"\bfrom\s+([a-zA-Z_][a-zA-Z0-9_]*)", sql, re.IGNORECASE)
        if match:
            return match.group(1)
        return None

    def _validate_columns(self, sql: str, table_name: str) -> None:
        select_match = re.search(
            r"select\s+(.*?)\s+from\s+([a-zA-Z_][a-zA-Z0-9_]*)",
            sql,
            re.IGNORECASE | re.DOTALL,
        )
        if not select_match:
            raise SQLValidationError("Invalid SELECT structure.")

        column_part = select_match.group(1).strip()

        if column_part == "*":
            return

        valid_columns = set(self.schema_manager.get_table_schema(table_name).keys())
        requested_columns = [c.strip() for c in column_part.split(",")]

        for col in requested_columns:
            col = col.split()[0]
            if "(" in col or ")" in col:
                continue
            if "." in col:
                col = col.split(".")[-1]
            if col not in valid_columns:
                raise SQLValidationError(f"Unknown column '{col}' in table '{table_name}'.")