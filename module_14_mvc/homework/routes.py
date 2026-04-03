from flask import Flask, render_template, redirect, url_for, abort
import sqlite3
from models import init_db, get_all_books, DATA, Book
from forms import BookForm

app: Flask = Flask(__name__)
app.secret_key = 'dev'


@app.route('/books')
def all_books() -> str:
    return render_template('index.html', books=get_all_books())


@app.route('/books/form', methods=['GET', 'POST'])
def get_books_form() -> str:
    form = BookForm()
    if form.validate_on_submit():
        with sqlite3.connect('table_books.db') as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO table_books (title, author) VALUES (?, ?)",
                (form.book_title.data, form.author_name.data)
            )
            conn.commit()
        return redirect(url_for('all_books'))
    return render_template('add_book.html', form=form)


@app.route('/author/<author_name>')  # Задача 3
def books_by_author(author_name: str) -> str:
    with sqlite3.connect('table_books.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM table_books WHERE author = ?", (author_name,))
        books = [Book(*row) for row in cursor.fetchall()]

    if not books:
        abort(404)

    return render_template('author_books.html', books=books, author=author_name)


@app.route('/books/<int:book_id>')
def book_detail(book_id: int) -> str:
    with sqlite3.connect('table_books.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM table_books WHERE id = ?", (book_id,))
        row = cursor.fetchone()

        if not row:
            abort(404)

        book_id_db, title, author, views = row
        cursor.execute("UPDATE table_books SET views = views + 1 WHERE id = ?", (book_id,))
        conn.commit()
        book = Book(book_id_db, title, author, views + 1)

    return render_template('book_detail.html', book=book)


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    init_db(DATA)
    app.run(debug=True)