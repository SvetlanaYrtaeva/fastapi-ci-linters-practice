import csv
from io import StringIO
from datetime import datetime

from flask import Flask, jsonify, request
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from models import Base, Author, Book, Student, ReceivingBook, PHONE_RE

DATABASE_URL = "sqlite:///library.db"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

app = Flask(__name__)


def init_db():
    Base.metadata.create_all(engine)


@app.route("/books_left/<int:author_id>", methods=["GET"])
def books_left(author_id):
    with SessionLocal() as session:
        issued_subq = (
            select(
                ReceivingBook.book_id.label("book_id"),
                func.count(ReceivingBook.id).label("issued_count"),
            )
            .where(ReceivingBook.date_of_return.is_(None))
            .group_by(ReceivingBook.book_id)
            .subquery()
        )

        stmt = (
            select(
                func.coalesce(
                    func.sum(Book.count - func.coalesce(issued_subq.c.issued_count, 0)),
                    0,
                )
            )
            .outerjoin(issued_subq, issued_subq.c.book_id == Book.id)
            .where(Book.author_id == author_id)
        )

        result = session.execute(stmt).scalar()
        return jsonify({
            "author_id": author_id,
            "books_left_count": int(result or 0),
        })


@app.route("/unread_books/<int:student_id>", methods=["GET"])
def unread_books(student_id):
    with SessionLocal() as session:
        authors_subq = (
            select(Book.author_id)
            .join(ReceivingBook, ReceivingBook.book_id == Book.id)
            .where(ReceivingBook.student_id == student_id)
            .distinct()
        )

        already_read_subq = (
            select(ReceivingBook.book_id)
            .where(ReceivingBook.student_id == student_id)
        )

        stmt = (
            select(Book.id, Book.name, Author.name, Author.surname)
            .join(Author, Author.id == Book.author_id)
            .where(Book.author_id.in_(authors_subq))
            .where(Book.id.not_in(already_read_subq))
            .order_by(Book.name)
        )

        rows = session.execute(stmt).all()
        return jsonify([
            {
                "book_id": r[0],
                "book_name": r[1],
                "author_name": r[2],
                "author_surname": r[3],
            }
            for r in rows
        ])


@app.route("/avg_books_this_month", methods=["GET"])
def avg_books_this_month():
    with SessionLocal() as session:
        month = datetime.now().strftime("%Y-%m")

        subq = (
            select(
                ReceivingBook.student_id,
                func.count(ReceivingBook.id).label("cnt"),
            )
            .where(func.strftime("%Y-%m", ReceivingBook.date_of_issue) == month)
            .group_by(ReceivingBook.student_id)
            .subquery()
        )

        stmt = select(func.coalesce(func.avg(subq.c.cnt), 0))
        avg_value = session.execute(stmt).scalar()

        return jsonify({
            "avg_books_this_month": round(float(avg_value or 0), 2),
        })


@app.route("/most_popular_book_high_grade", methods=["GET"])
def most_popular_book_high_grade():
    with SessionLocal() as session:
        students_subq = select(Student.id).where(Student.average_score > 4.0)

        stmt = (
            select(
                Book.id,
                Book.name,
                Author.name,
                Author.surname,
                func.count(ReceivingBook.id).label("cnt"),
            )
            .join(ReceivingBook, ReceivingBook.book_id == Book.id)
            .join(Student, Student.id == ReceivingBook.student_id)
            .join(Author, Author.id == Book.author_id)
            .where(Student.id.in_(students_subq))
            .group_by(Book.id, Book.name, Author.name, Author.surname)
            .order_by(func.count(ReceivingBook.id).desc(), Book.name)
            .limit(1)
        )

        row = session.execute(stmt).first()
        if not row:
            return jsonify({
                "book_id": None,
                "book_name": None,
                "author": None,
                "count": 0,
            })

        return jsonify({
            "book_id": row[0],
            "book_name": row[1],
            "author": f"{row[2]} {row[3]}",
            "count": row[4],
        })


@app.route("/top10_readers", methods=["GET"])
def top10_readers():
    with SessionLocal() as session:
        year = datetime.now().strftime("%Y")

        stmt = (
            select(
                Student.id,
                Student.name,
                Student.surname,
                func.count(ReceivingBook.id).label("cnt"),
            )
            .join(ReceivingBook, ReceivingBook.student_id == Student.id)
            .where(func.strftime("%Y", ReceivingBook.date_of_issue) == year)
            .group_by(Student.id, Student.name, Student.surname)
            .order_by(func.count(ReceivingBook.id).desc(), Student.id)
            .limit(10)
        )

        rows = session.execute(stmt).all()
        return jsonify([
            {
                "student_id": r[0],
                "name": r[1],
                "surname": r[2],
                "books_count": r[3],
            }
            for r in rows
        ])


@app.route("/bulk_students", methods=["POST"])
def bulk_students():
    if "file" not in request.files:
        return jsonify({"error": "file is required"}), 400

    file = request.files["file"]
    text = file.read().decode("utf-8")
    reader = csv.DictReader(StringIO(text), delimiter=";")

    required = {"name", "surname", "phone", "email", "average_score", "scholarship"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        return jsonify({"error": "wrong csv headers"}), 400

    rows = []
    for row in reader:
        phone = row["phone"].strip()
        if not PHONE_RE.match(phone):
            return jsonify({"error": f"invalid phone: {phone}"}), 400

        rows.append({
            "name": row["name"].strip(),
            "surname": row["surname"].strip(),
            "phone": phone,
            "email": row["email"].strip(),
            "average_score": float(row["average_score"]),
            "scholarship": row["scholarship"].strip().lower() in ("1", "true", "yes", "да"),
        })

    with SessionLocal() as session:
        session.bulk_insert_mappings(Student, rows)
        session.commit()

    return jsonify({"inserted": len(rows)})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)