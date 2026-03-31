from __future__ import annotations

import sqlite3
from typing import Any, Dict, List

from app.llm_adapter import LLMAdapter
from app.schema_manager import SchemaManager
from app.sql_validator import SQLValidator, SQLValidationError


class QueryService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.schema_manager = SchemaManager(conn)
        self.validator = SQLValidator(conn)
        self.llm_adapter = LLMAdapter()

    def list_tables(self) -> List[str]:
        return self.schema_manager.list_tables()

    def run_sql(self, sql: str) -> Dict[str, Any]:
        self.validator.validate(sql)
        cursor = self.conn.execute(sql)
        rows = [dict(row) for row in cursor.fetchall()]
        return {
            "sql": sql,
            "rows": rows,
        }

    def ask(self, question: str) -> Dict[str, Any]:
        schema_info = self.schema_manager.get_all_schema_info()
        generated_sql = self.llm_adapter.generate_sql(question, schema_info)
        self.validator.validate(generated_sql)

        cursor = self.conn.execute(generated_sql)
        rows = [dict(row) for row in cursor.fetchall()]

        return {
            "question": question,
            "generated_sql": generated_sql,
            "rows": rows,
        }