from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, Float, Boolean, Date, DateTime
from sqlalchemy.ext.hybrid import hybrid_property


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Book(db.Model):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    count = Column(Integer, default=1)
    release_date = Column(Date, nullable=False)
    author_id = Column(Integer, nullable=False)


class Author(db.Model):
    __tablename__ = 'authors'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)


class Student(db.Model):
    __tablename__ = 'students'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, nullable=False)
    average_score = Column(Float, nullable=False)
    scholarship = Column(Boolean, nullable=False, default=False)

    @classmethod
    def has_scholarship(cls):
        return db.session.query(cls).filter(cls.scholarship == True).all()

    @classmethod
    def above_average_score(cls, threshold):
        return db.session.query(cls).filter(cls.average_score > threshold).all()


class ReceivingBook(db.Model):
    __tablename__ = 'receiving_books'

    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, nullable=False)
    student_id = Column(Integer, nullable=False)
    date_of_issue = Column(DateTime, nullable=False)
    date_of_return = Column(DateTime, nullable=True)

    @hybrid_property
    def count_date_with_book(self):
        now = datetime.utcnow()
        if self.date_of_return:
            delta = self.date_of_return - self.date_of_issue
        else:
            delta = now - self.date_of_issue
        return delta.days


@app.route('/books', methods=['GET'])
def get_all_books():
    books = db.session.query(Book).all()
    result = []
    for book in books:
        result.append({
            'id': book.id,
            'name': book.name,
            'count': book.count,
            'release_date': book.release_date.isoformat(),
            'author_id': book.author_id,
        })
    return jsonify(result)


@app.route('/books/search', methods=['GET'])
def search_books_by_name():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify({'error': 'Parameter "q" is required'}), 400

    books = db.session.query(Book) \
                      .filter(Book.name.ilike(f'%{q}%')) \
                      .all()
    result = []
    for book in books:
        result.append({
            'id': book.id,
            'name': book.name,
            'count': book.count,
            'release_date': book.release_date.isoformat(),
            'author_id': book.author_id,
        })
    return jsonify(result)


@app.route('/debtors', methods=['GET'])
def get_debtors():
    fourteen_days_ago = datetime.utcnow() - timedelta(days=14)
    records = db.session.query(ReceivingBook) \
                         .filter(
                             ReceivingBook.date_of_return == None,
                             ReceivingBook.date_of_issue <= fourteen_days_ago,
                         ) \
                         .all()

    result = []
    for record in records:
        result.append({
            'id': record.id,
            'book_id': record.book_id,
            'student_id': record.student_id,
            'date_of_issue': record.date_of_issue.isoformat(),
            'days_with_book': record.count_date_with_book,
        })
    return jsonify(result)


@app.route('/issue', methods=['POST'])
def issue_book():
    data = request.get_json()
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

    existing = db.session.query(ReceivingBook) \
                          .filter(
                              ReceivingBook.book_id == book_id,
                              ReceivingBook.student_id == student_id,
                              ReceivingBook.date_of_return == None,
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
    book_id = data.get('book_id')
    student_id = data.get('student_id')

    if not book_id or not student_id:
        return jsonify({'error': 'book_id and student_id are required'}), 400

    record = db.session.query(ReceivingBook) \
                        .filter(
                            ReceivingBook.book_id == book_id,
                            ReceivingBook.student_id == student_id,
                            ReceivingBook.date_of_return == None,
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
    with app.app_context():
        db.create_all()
    app.run(debug=True)