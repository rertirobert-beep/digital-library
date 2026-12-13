import sqlite3

DB_NAME = "library.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()


    conn.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        year INTEGER,
        filename TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("База данных успешно создана!")
