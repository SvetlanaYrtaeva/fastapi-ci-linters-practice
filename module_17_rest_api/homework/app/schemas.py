from marshmallow import Schema, fields, validates, ValidationError, post_load
from models import get_book_by_title, Book, Author, get_author_by_id

class AuthorSchema(Schema):
    id = fields.Int(dump_only=True)
    first_name = fields.Str(required=True)
    last_name = fields.Str(required=True)
    middle_name = fields.Str()

    @post_load
    def create_author(self, data: dict) -> Author:
        return Author(**data)

class BookSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    author_id = fields.Int(required=True)
    author = fields.Method('get_author')

    def get_author(self, obj):
        if hasattr(obj, 'author_id') and obj.author_id:
            author = get_author_by_id(obj.author_id)
            if author:
                return {
                    'id': author.id,
                    'first_name': author.first_name,
                    'last_name': author.last_name,
                    'middle_name': author.middle_name
                }
        return None

    @validates('title')
    def validate_title(self, title: str) -> None:
        if get_book_by_title(title):
            raise ValidationError(f'Book with title "{title}" already exists')

    @validates('author_id')
    def validate_author_id(self, author_id: int) -> None:
        if not get_author_by_id(author_id):
            raise ValidationError('Author not found')

    @post_load
    def create_book(self, data: dict) -> Book:
        return Book(**data)