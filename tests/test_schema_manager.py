import sqlite3
import pandas as pd

from app.schema_manager import SchemaManager


def test_infer_schema_from_dataframe():
    conn = sqlite3.connect(":memory:")
    sm = SchemaManager(conn)

    df = pd.DataFrame({
        "name": ["a", "b"],
        "age": [20, 30],
        "salary": [1000.5, 2000.0],
    })

    schema = sm.infer_schema_from_dataframe(df)
    assert schema == {
        "name": "TEXT",
        "age": "INTEGER",
        "salary": "REAL",
    }


def test_create_table_and_list_tables():
    conn = sqlite3.connect(":memory:")
    sm = SchemaManager(conn)

    sm.create_table("employees", {"name": "TEXT", "age": "INTEGER"})
    tables = sm.list_tables()

    assert "employees" in tables
    schema = sm.get_table_schema("employees")
    assert schema == {"name": "TEXT", "age": "INTEGER"}