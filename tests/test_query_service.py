import sqlite3
import pytest

from app.query_service import QueryService
from app.schema_manager import SchemaManager
from app.sql_validator import SQLValidationError


def setup_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    sm = SchemaManager(conn)
    sm.create_table("employees", {"name": "TEXT", "department": "TEXT"})
    conn.execute('INSERT INTO employees (name, department) VALUES (?, ?)', ("Alice", "IT"))
    conn.execute('INSERT INTO employees (name, department) VALUES (?, ?)', ("Bob", "HR"))
    conn.commit()
    return conn


def test_run_sql():
    conn = setup_db()
    qs = QueryService(conn)

    result = qs.run_sql("SELECT name FROM employees;")
    assert len(result["rows"]) == 2
    assert result["rows"][0]["name"] == "Alice"


def test_ask_generates_sql_and_returns_rows():
    conn = setup_db()
    qs = QueryService(conn)

    result = qs.ask("show all employees")
    assert "generated_sql" in result
    assert len(result["rows"]) >= 1


def test_invalid_generated_sql_is_blocked():
    conn = setup_db()
    qs = QueryService(conn)

    class BadLLM:
        def generate_sql(self, question, schema_info):
            return "DROP TABLE employees;"

    qs.llm_adapter = BadLLM()

    with pytest.raises(SQLValidationError):
        qs.ask("please remove everything")


def test_delete_from_llm_is_blocked():
    conn = setup_db()
    qs = QueryService(conn)

    class BadLLM:
        def generate_sql(self, question, schema_info):
            return "DELETE FROM employees;"

    qs.llm_adapter = BadLLM()

    with pytest.raises(SQLValidationError):
        qs.ask("delete everything")