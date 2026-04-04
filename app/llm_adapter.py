from __future__ import annotations

import json
import os
from typing import Dict

from openai import OpenAI


class LLMAdapter:
    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set.")

        self.model = os.getenv("OPENAI_MODEL", "gpt-5.4")
        self.client = OpenAI(api_key=api_key)

    def generate_sql(self, user_question: str, schema_info: Dict[str, Dict[str, str]]) -> str:
        if not schema_info:
            raise ValueError("No tables available.")

        schema_text = json.dumps(schema_info, indent=2)

        system_prompt = (
            "You convert natural language questions into SQLite SQL.\n"
            "Return only one SQL query.\n"
            "Do not include markdown.\n"
            "Do not include explanations.\n"
            "Prefer simple SELECT queries.\n"
            "Never invent tables or columns that are not in the schema.\n"
            "If the request asks for deletion, insertion, update, drop, or other unsafe actions, "
            "still return the SQL you think matches the request."
        )

        user_prompt = (
            f"Database schema:\n{schema_text}\n\n"
            f"User question:\n{user_question}\n\n"
            "Return exactly one SQLite SQL query as plain text."
        )

        response = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_output_tokens=200,
        )

        sql = response.output_text.strip()

        if sql.startswith("```"):
            sql = sql.strip("`")
            sql = sql.replace("sql\n", "", 1).strip()

        return sql
