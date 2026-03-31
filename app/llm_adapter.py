from __future__ import annotations

from typing import Dict


class LLMAdapter:
    def generate_sql(self, user_question: str, schema_info: Dict[str, Dict[str, str]]) -> str:
        question = user_question.strip().lower()

        if not schema_info:
            raise ValueError("No tables available.")

        first_table = list(schema_info.keys())[0]
        first_columns = list(schema_info[first_table].keys())

        if "delete" in question or "remove" in question:
            return f"DELETE FROM {first_table};"

        if "drop" in question:
            return f"DROP TABLE {first_table};"

        if "all" in question or "show" in question:
            return f"SELECT * FROM {first_table} LIMIT 5;"

        if "count" in question or "how many" in question:
            return f"SELECT COUNT(*) FROM {first_table};"

        if "name" in question and "department" in question and len(first_columns) >= 2:
            wanted = []
            for col in ["name", "department"]:
                if col in first_columns:
                    wanted.append(col)
            if wanted:
                return f"SELECT {', '.join(wanted)} FROM {first_table} LIMIT 10;"

        return f"SELECT * FROM {first_table} LIMIT 5;"