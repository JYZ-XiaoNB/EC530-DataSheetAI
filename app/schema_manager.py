from __future__ import annotations

import sqlite3
from typing import Dict, List, Tuple


class SchemaManager:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list_tables(self) -> List[str]:
        cursor = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        return [row[0] for row in cursor.fetchall()]

    def get_table_schema(self, table_name: str) -> Dict[str, str]:
        cursor = self.conn.execute(f"PRAGMA table_info({table_name})")
        rows = cursor.fetchall()
        schema = {}
        for row in rows:
            col_name = row[1]
            col_type = row[2].upper()
            if col_name != "id":
                schema[col_name] = col_type
        return schema

    def normalize_column_name(self, name: str) -> str:
        return name.strip().lower().replace(" ", "_")

    def infer_sqlite_type(self, pandas_dtype: str) -> str:
        dtype = str(pandas_dtype).lower()
        if "int" in dtype:
            return "INTEGER"
        if "float" in dtype:
            return "REAL"
        return "TEXT"

    def infer_schema_from_dataframe(self, df) -> Dict[str, str]:
        schema = {}
        for col in df.columns:
            normalized = self.normalize_column_name(col)
            schema[normalized] = self.infer_sqlite_type(df[col].dtype)
        return schema

    def schemas_match(self, csv_schema: Dict[str, str], table_schema: Dict[str, str]) -> bool:
        return csv_schema == table_schema

    def create_table(self, table_name: str, schema: Dict[str, str]) -> None:
        columns = ['id INTEGER PRIMARY KEY AUTOINCREMENT']
        for name, col_type in schema.items():
            columns.append(f'"{name}" {col_type}')
        sql = f'CREATE TABLE "{table_name}" ({", ".join(columns)})'
        self.conn.execute(sql)
        self.conn.commit()

    def get_all_schema_info(self) -> Dict[str, Dict[str, str]]:
        info = {}
        for table in self.list_tables():
            info[table] = self.get_table_schema(table)
        return info