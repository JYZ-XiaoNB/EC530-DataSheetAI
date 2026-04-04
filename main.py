from app.data_loader import load_csv
from app.query_service import QueryService


def main():
    load_csv("data/employees.csv", "employees")
    qs = QueryService()

    while True:
        q = input("Ask: ")
        if q == "exit":
            break
        print(qs.ask(q))


if __name__ == "__main__":
    main()
