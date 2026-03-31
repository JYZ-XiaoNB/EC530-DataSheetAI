from __future__ import annotations

from app.data_loader import DataLoader
from app.query_service import QueryService
from app.sql_validator import SQLValidationError


class CLI:
    def __init__(self, conn):
        self.conn = conn
        self.loader = DataLoader(conn)
        self.service = QueryService(conn)

    def run(self) -> None:
        print("DataSheetAI CLI")
        print("Commands:")
        print("  load <csv_path> <table_name>")
        print("  tables")
        print("  sql <SELECT ...>")
        print("  ask <natural language question>")
        print("  exit")

        while True:
            try:
                raw = input("\n> ").strip()
                if not raw:
                    continue

                if raw.lower() == "exit":
                    print("Goodbye.")
                    break

                if raw.startswith("load "):
                    parts = raw.split(maxsplit=2)
                    if len(parts) < 3:
                        print("Usage: load <csv_path> <table_name>")
                        continue
                    csv_path = parts[1]
                    table_name = parts[2]
                    message = self.loader.load_csv(csv_path, table_name)
                    print(message)
                    continue

                if raw == "tables":
                    tables = self.service.list_tables()
                    print("Tables:", tables)
                    continue

                if raw.startswith("sql "):
                    sql = raw[4:]
                    result = self.service.run_sql(sql)
                    print("SQL:", result["sql"])
                    print("Rows:")
                    for row in result["rows"]:
                        print(row)
                    continue

                if raw.startswith("ask "):
                    question = raw[4:]
                    result = self.service.ask(question)
                    print("Generated SQL:", result["generated_sql"])
                    print("Rows:")
                    for row in result["rows"]:
                        print(row)
                    continue

                print("Unknown command.")

            except SQLValidationError as e:
                print("Validation error:", e)
            except FileNotFoundError:
                print("File not found.")
            except Exception as e:
                print("Error:", e)