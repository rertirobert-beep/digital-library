import os
from flask import Flask, render_template, request, redirect, url_for
from db import get_db, init_db

app = Flask(__name__)
UPLOAD_FOLDER = "static/books"


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    conn = get_db()

    if query:
        search = f"%{query}%"
        books = conn.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY id DESC",
            (search, search)
        ).fetchall()
    else:
        books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()

    conn.close()
    return render_template("index.html", books=books, query=query)


@app.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        year = request.form.get("year", "").strip()
        file = request.files.get("pdf")

        if title and author and file and file.filename.endswith(".pdf"):
            filename = os.path.basename(file.filename)
            file.save(os.path.join(UPLOAD_FOLDER, filename))

            conn = get_db()
            conn.execute(
                "INSERT INTO books (title, author, year, filename) VALUES (?, ?, ?, ?)",
                (title, author, int(year) if year.isdigit() else None, filename)
            )
            conn.commit()
            conn.close()

            return redirect(url_for("index"))

    return render_template("add.html")

# <int:book_id> означает: возьми число из адреса (например, /book/1) и передай его в переменную book_id
@app.route("/book/<int:book_id>")
def book_detail(book_id):
    conn = get_db()
    # fetchone() берёт одну конкретную строку (а не список, как fetchall)
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()

    # Если книги с таким id нет в базе — возвращаем ошибку 404 (Страница не найдена)
    if book is None:
        return "Книга не найдена", 404

    return render_template("book.html", book=book)


# Удалять данные правильно только через POST-запрос (чтобы нельзя было случайно удалить книгу просто перейдя по ссылке)
@app.route("/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    conn = get_db()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

    if book:
        # Собираем путь к PDF-файлу и удаляем его с диска, если он там есть
        file_path = os.path.join(UPLOAD_FOLDER, book["filename"])
        if os.path.exists(file_path):
            os.remove(file_path)

        # Удаляем саму запись о книге из таблицы books
        conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()

    conn.close()
    return redirect(url_for("index"))  # Возвращаем пользователя на главную

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001)
