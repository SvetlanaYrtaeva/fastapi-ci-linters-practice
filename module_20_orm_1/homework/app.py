from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from models import db, Book, Student, ReceivingBook


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


@app.before_request
def setup():
    if not db.engine.dialect.has_table(db.engine, 'books'):
        with app.app_context():
            db.create_all()


@app.route('/books', methods=['GET'])
def get_all_books():
    books = Book.query.all()
    result = [
        {
            'id': book.id,
            'name': book.name,
            'count': book.count,
            'release_date': book.release_date.isoformat(),
            'author_id': book.author_id,
        }
        for book in books
    ]
    return jsonify(result)


@app.route('/books/search', methods=['GET'])
def search_books_by_name():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify({'error': 'Parameter "q" is required'}), 400
    books = Book.query.filter(Book.name.ilike(f'%{q}%')).all()
    result = [
        {
            'id': book.id,
            'name': book.name,
            'count': book.count,
            'release_date': book.release_date.isoformat(),
            'author_id': book.author_id,
        }
        for book in books
    ]
    return jsonify(result)


@app.route('/debtors', methods=['GET'])
def get_debtors():
    fourteen_days_ago = datetime.utcnow() - timedelta(days=14)
    records = ReceivingBook.query.filter(
        ReceivingBook.date_of_return.is_(None),
        ReceivingBook.date_of_issue <= fourteen_days_ago,
    ).all()

    result = [
        {
            'id': record.id,
            'book_id': record.book_id,
            'student_id': record.student_id,
            'date_of_issue': record.date_of_issue.isoformat(),
            'days_with_book': record.count_date_with_book,
        }
        for record in records
    ]
    return jsonify(result)


@app.route('/issue', methods=['POST'])
def issue_book():
    data = request.get_json()
    if data is None:
        return jsonify({'error': 'Request body must be JSON'}), 400

    book_id = data.get('book_id')
    student_id = data.get('student_id')

    if not book_id or not student_id:
        return jsonify({'error': 'book_id and student_id are required'}), 400

    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({'error': 'Book not found'}), 404

    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'error': 'Student not found'}), 404

    existing = ReceivingBook.query.filter(
        ReceivingBook.book_id == book_id,
        ReceivingBook.student_id == student_id,
        ReceivingBook.date_of_return.is_(None),
    ).first()

    if existing:
        return jsonify({'error': 'Book is already issued to this student'}), 400

    new_record = ReceivingBook(
        book_id=book_id,
        student_id=student_id,
        date_of_issue=datetime.utcnow(),
    )
    db.session.add(new_record)
    db.session.commit()

    return jsonify({
        'message': 'Book issued successfully',
        'record_id': new_record.id,
    }), 201


@app.route('/return', methods=['POST'])
def return_book():
    data = request.get_json()
    if data is None:
        return jsonify({'error': 'Request body must be JSON'}), 400

    book_id = data.get('book_id')
    student_id = data.get('student_id')

    if not book_id or not student_id:
        return jsonify({'error': 'book_id and student_id are required'}), 400

    record = ReceivingBook.query.filter(
        ReceivingBook.book_id == book_id,
        ReceivingBook.student_id == student_id,
        ReceivingBook.date_of_return.is_(None),
    ).first()

    if not record:
        return jsonify({'error': 'No active record found for this student and book'}), 404

    record.date_of_return = datetime.utcnow()
    db.session.commit()

    return jsonify({
        'message': 'Book returned successfully',
        'days_with_book': record.count_date_with_book,
    })


if __name__ == '__main__':
    app.run(debug=True)