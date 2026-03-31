import sqlite3
import pytest

from app.schema_manager import SchemaManager
from app.sql_validator import SQLValidator, SQLValidationError


def setup_db():
    conn = sqlite3.connect(":memory:")
    sm = SchemaManager(conn)
    sm.create_table("employees", {"name": "TEXT", "department": "TEXT"})
    conn.execute('INSERT INTO employees (name, department) VALUES (?, ?)', ("Alice", "IT"))
    conn.commit()
    return conn


def test_valid_select_passes():
    conn = setup_db()
    validator = SQLValidator(conn)
    validator.validate("SELECT name, department FROM employees;")


def test_non_select_fails():
    conn = setup_db()
    validator = SQLValidator(conn)
    with pytest.raises(SQLValidationError):
        validator.validate("DELETE FROM employees;")


def test_unknown_table_fails():
    conn = setup_db()
    validator = SQLValidator(conn)
    with pytest.raises(SQLValidationError):
        validator.validate("SELECT * FROM unknown_table;")


def test_unknown_column_fails():
    conn = setup_db()
    validator = SQLValidator(conn)
    with pytest.raises(SQLValidationError):
        validator.validate("SELECT salary FROM employees;")