from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Date, DateTime,
)
from sqlalchemy.ext.hybrid import hybrid_property
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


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

    @count_date_with_book.expression
    def count_date_with_book(cls):
        from sqlalchemy import case, func

        now = func.current_timestamp()
        date_return = cls.date_of_return
        date_issue = cls.date_of_issue

        effective_return = case(
            (date_return.is_(None), now),
            else_=date_return
        )

        diff = func.julianday(effective_return) - func.julianday(date_issue)
        return func.cast(diff, Integer)