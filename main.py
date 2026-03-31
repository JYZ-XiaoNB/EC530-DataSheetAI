from app.db import Database
from app.cli import CLI


def main():
    db = Database("app.db")
    conn = db.connect()
    cli = CLI(conn)
    cli.run()
    conn.close()


if __name__ == "__main__":
    main()