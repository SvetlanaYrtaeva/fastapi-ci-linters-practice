from flask import Flask, request
from flask_restful import Api, Resource, abort
from marshmallow import ValidationError

from models import (
    DATA, init_db, get_all_books, add_book, get_book_by_id, update_book_by_id,
    delete_book_by_id, add_author, get_author_by_id, delete_author_by_id, get_books_by_author_id
)
from schemas import BookSchema, AuthorSchema

app = Flask(__name__)
api = Api(app)

class BookList(Resource):
    def get(self): return BookSchema(many=True).dump(get_all_books()), 200
    def post(self):
        data = request.json
        try:
            book = BookSchema().load(data)
        except ValidationError as exc: return exc.messages, 400
        book = add_book(book)
        return BookSchema().dump(book), 201

class BookResource(Resource):
    def get(self, book_id: int):
        book = get_book_by_id(book_id)
        if not book: abort(404, message="Book not found")
        return BookSchema().dump(book), 200

    def put(self, book_id: int):
        book = get_book_by_id(book_id)
        if not book: abort(404, message="Book not found")
        data = request.json
        try:
            new_book_data = BookSchema().load(data)
            new_book_data.id = book_id
            update_book_by_id(new_book_data)
            return BookSchema().dump(new_book_data), 200
        except ValidationError as exc: return exc.messages, 400

    def delete(self, book_id: int):
        book = get_book_by_id(book_id)
        if not book: abort(404, message="Book not found")
        delete_book_by_id(book_id)
        return {'message': 'Book deleted'}, 200

class AuthorListResource(Resource):
    def post(self):
        data = request.json
        try:
            author = AuthorSchema().load(data)
            author = add_author(author)
            return AuthorSchema().dump(author), 201
        except ValidationError as exc: return exc.messages, 400

class AuthorResource(Resource):
    def get(self, author_id: int):
        author = get_author_by_id(author_id)
        if not author: abort(404, message="Author not found")
        books = get_books_by_author_id(author_id)
        return BookSchema(many=True).dump(books), 200

    def delete(self, author_id: int):
        author = get_author_by_id(author_id)
        if not author: abort(404, message="Author not found")
        delete_author_by_id(author_id)
        return {'message': 'Author and all books deleted'}, 200

api.add_resource(BookList, '/api/books')
api.add_resource(BookResource, '/api/books/<int:book_id>')
api.add_resource(AuthorListResource, '/api/authors/')
api.add_resource(AuthorResource, '/api/authors/<int:author_id>')

if __name__ == '__main__':
    init_db(initial_records=DATA)
    app.run(debug=True)