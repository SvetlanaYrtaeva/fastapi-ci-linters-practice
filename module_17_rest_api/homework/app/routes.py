from flask import Flask, request
from flask_restful import Api, Resource, abort
from marshmallow import ValidationError
import sqlite3

from models import (
    DATA, init_db, get_all_books, add_book, get_book_by_id,
    update_book_by_id, delete_book_by_id, add_author, get_author_by_id
)
from schemas import BookSchema, AuthorSchema

app = Flask(__name__)
api = Api(app)

class BookList(Resource):
    def get(self) -> tuple[list[dict], int]:
        schema = BookSchema()
        return schema.dump(get_all_books(), many=True), 200

    def post(self) -> tuple[dict, int]:
        data = request.json
        schema = BookSchema()
        try:
            book = schema.load(data)
        except ValidationError as exc:
            return exc.messages, 400
        book = add_book(book)
        return schema.dump(book), 201

class BookResource(Resource):
    def get(self, book_id: int) -> tuple[dict, int]:
        book = get_book_by_id(book_id)
        if not book:
            abort(404, message="Book not found")
        schema = BookSchema()
        return schema.dump(book), 200

    def put(self, book_id: int) -> tuple[dict, int]:
        book = get_book_by_id(book_id)
        if not book:
            abort(404, message="Book not found")
        data = request.json
        schema = BookSchema()
        try:
            new_book_data = schema.load(data)
            new_book_data.id = book_id
            update_book_by_id(new_book_data)
            return schema.dump(new_book_data), 200
        except ValidationError as exc:
            return exc.messages, 400

    def delete(self, book_id: int) -> tuple[dict, int]:
        book = get_book_by_id(book_id)
        if not book:
            abort(404, message="Book not found")
        delete_book_by_id(book_id)
        return {'message': 'Book deleted'}, 200

class AuthorListResource(Resource):
    def post(self) -> tuple[dict, int]:
        data = request.json
        schema = AuthorSchema()
        try:
            author = schema.load(data)
            author = add_author(author)
            return schema.dump(author), 201
        except ValidationError as exc:
            return exc.messages, 400

class AuthorResource(Resource):
    def get(self, author_id: int) -> tuple[list[dict], int]:
        author = get_author_by_id(author_id)
        if not author:
            abort(404, message="Author not found")
        with sqlite3.connect('table_books.db') as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM books WHERE author_id = ?", (author_id,))
            books = [Book(id=r[0], title=r[1], author_id=r[2]) for r in cursor.fetchall()]
        schema = BookSchema(many=True)
        return schema.dump(books), 200

    def delete(self, author_id: int) -> tuple[dict, int]:
        author = get_author_by_id(author_id)
        if not author:
            abort(404, message="Author not found")
        with sqlite3.connect('table_books.db') as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM authors WHERE id = ?", (author_id,))
            conn.commit()
        return {'message': 'Author and all books deleted'}, 200

api.add_resource(BookList, '/api/books')
api.add_resource(BookResource, '/api/books/<int:book_id>')
api.add_resource(AuthorListResource, '/api/authors/')
api.add_resource(AuthorResource, '/api/authors/<int:author_id>')

if __name__ == '__main__':
    init_db(initial_records=DATA)
    app.run(debug=True)