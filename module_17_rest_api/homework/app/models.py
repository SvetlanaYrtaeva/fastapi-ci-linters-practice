import sqlite3
from dataclasses import dataclass
from typing import Optional, Union, List, Dict

DATABASE_NAME = 'table_books.db'
BOOKS_TABLE_NAME = 'books'
AUTHORS_TABLE_NAME = 'authors'

DATA = [
    {'id': 0, 'title': 'A Byte of Python', 'author': 'Swaroop C. H.'},
    {'id': 1, 'title': 'Moby-Dick; or, The Whale', 'author': 'Herman Melville'},
    {'id': 3, 'title': 'War and Peace', 'author': 'Leo Tolstoy'},
]


@dataclass
class Author:
    id: Optional[int] = None
    first_name: str = None
    last_name: str = None
    middle_name: Optional[str] = None

    def __getitem__(self, item: str) -> Union[int, str]: return getattr(self, item)


@dataclass
class Book:
    title: str
    author_id: int
    id: Optional[int] = None

    def __getitem__(self, item: str) -> Union[int, str]: return getattr(self, item)


def _execute_with_fk(conn):
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    return cursor


def init_db(initial_records: List[Dict]) -> None:
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = _execute_with_fk(conn)

    cursor.executescript(f"""
        CREATE TABLE IF NOT EXISTS `{AUTHORS_TABLE_NAME}` (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL, last_name TEXT NOT NULL, middle_name TEXT
        );
        CREATE TABLE IF NOT EXISTS `{BOOKS_TABLE_NAME}`(
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            title TEXT NOT NULL,
            author_id INTEGER REFERENCES `{AUTHORS_TABLE_NAME}`(id) ON DELETE CASCADE
        );
    """)

    authors_data = [('Swaroop', 'C. H.', None), ('Herman', 'Melville', None), ('Leo', 'Tolstoy', None)]
    cursor.executemany("INSERT OR IGNORE INTO authors (first_name, last_name, middle_name) VALUES (?, ?, ?)",
                       authors_data)

    author_map = {}
    cursor.execute("SELECT id, first_name || ' ' || last_name FROM authors")
    for row in cursor.fetchall(): author_map[row[1]] = row[0]

    books_data = [(item['title'], author_map.get(item['author'])) for item in initial_records if
                  item['author'] in author_map]
    if books_data: cursor.executemany(f"INSERT INTO `{BOOKS_TABLE_NAME}` (title, author_id) VALUES (?, ?)", books_data)

    conn.commit()
    conn.close()


def _get_book_obj_from_row(row: tuple) -> Book:
    return Book(id=row[0], title=row[1], author_id=row[2])


def get_all_books() -> list[Book]:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f'SELECT * FROM `{BOOKS_TABLE_NAME}`')
        return [_get_book_obj_from_row(row) for row in cursor.fetchall()]


def add_book(book: Book) -> Book:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"INSERT INTO `{BOOKS_TABLE_NAME}` (title, author_id) VALUES (?, ?)",
                       (book.title, book.author_id))
        book.id = cursor.lastrowid;
        conn.commit();
        return book


def get_book_by_id(book_id: int) -> Optional[Book]:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"SELECT * FROM `{BOOKS_TABLE_NAME}` WHERE id = ?", (book_id,))
        row = cursor.fetchone()
        return _get_book_obj_from_row(row) if row else None


def update_book_by_id(book: Book) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"UPDATE `{BOOKS_TABLE_NAME}` SET title = ?, author_id = ? WHERE id = ?",
                       (book.title, book.author_id, book.id))
        conn.commit()


def delete_book_by_id(book_id: int) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"DELETE FROM `{BOOKS_TABLE_NAME}` WHERE id = ?", (book_id,))
        conn.commit()


def get_author_by_id(author_id: int) -> Optional[Author]:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"SELECT * FROM `{AUTHORS_TABLE_NAME}` WHERE id = ?", (author_id,))
        row = cursor.fetchone()
        return Author(id=row[0], first_name=row[1], last_name=row[2], middle_name=row[3]) if row else None


def add_author(author: Author) -> Author:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"INSERT INTO `{AUTHORS_TABLE_NAME}` (first_name, last_name, middle_name) VALUES (?, ?, ?)",
                       (author.first_name, author.last_name, author.middle_name))
        author.id = cursor.lastrowid;
        conn.commit();
        return author


def delete_author_by_id(author_id: int) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"DELETE FROM `{AUTHORS_TABLE_NAME}` WHERE id = ?", (author_id,))
        conn.commit()


def get_books_by_author_id(author_id: int) -> list[Book]:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"SELECT * FROM `{BOOKS_TABLE_NAME}` WHERE author_id = ?", (author_id,))
        return [_get_book_obj_from_row(row) for row in cursor.fetchall()]


def get_book_by_title(book_title: str) -> Optional[Book]:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = _execute_with_fk(conn)
        cursor.execute(f"SELECT * FROM `{BOOKS_TABLE_NAME}` WHERE title = ?", (book_title,))
        row = cursor.fetchone()
        return _get_book_obj_from_row(row) if row else None