from __future__ import annotations

import pandas as pd
import sqlite3

from app.schema_manager import SchemaManager


class DataLoader:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.schema_manager = SchemaManager(conn)

    def load_csv(self, csv_path: str, table_name: str) -> str:
        df = pd.read_csv(csv_path)

        # normalize columns
        df.columns = [self.schema_manager.normalize_column_name(c) for c in df.columns]

        csv_schema = self.schema_manager.infer_schema_from_dataframe(df)
        existing_tables = self.schema_manager.list_tables()

        if table_name in existing_tables:
            existing_schema = self.schema_manager.get_table_schema(table_name)
            if self.schema_manager.schemas_match(csv_schema, existing_schema):
                self._insert_rows(table_name, df)
                return f"Appended {len(df)} rows into existing table '{table_name}'."
            else:
                new_table_name = f"{table_name}_new"
                self.schema_manager.create_table(new_table_name, csv_schema)
                self._insert_rows(new_table_name, df)
                return (
                    f"Schema mismatch. Created new table '{new_table_name}' "
                    f"and inserted {len(df)} rows."
                )
        else:
            self.schema_manager.create_table(table_name, csv_schema)
            self._insert_rows(table_name, df)
            return f"Created table '{table_name}' and inserted {len(df)} rows."

    def _insert_rows(self, table_name: str, df) -> None:
        columns = list(df.columns)
        placeholders = ", ".join(["?"] * len(columns))
        col_sql = ", ".join([f'"{c}"' for c in columns])

        sql = f'INSERT INTO "{table_name}" ({col_sql}) VALUES ({placeholders})'
        values = [tuple(row) for row in df.itertuples(index=False, name=None)]

        self.conn.executemany(sql, values)
        self.conn.commit()