from __future__ import annotations

import re
from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)

    books: Mapped[List["Book"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
    )


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    release_date: Mapped[date] = mapped_column(Date, nullable=False)
    author_id: Mapped[int] = mapped_column(
        ForeignKey("authors.id", ondelete="CASCADE"),
        nullable=False,
    )

    author: Mapped["Author"] = relationship(back_populates="books")

    receiving_records: Mapped[List["ReceivingBook"]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan",
    )

    students: Mapped[List["Student"]] = association_proxy("receiving_records", "student")


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    average_score: Mapped[float] = mapped_column(Float, nullable=False)
    scholarship: Mapped[bool] = mapped_column(Boolean, nullable=False)

    receiving_records: Mapped[List["ReceivingBook"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
    )

    books: Mapped[List["Book"]] = association_proxy("receiving_records", "book")


class ReceivingBook(Base):
    __tablename__ = "receiving_books"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id", ondelete="CASCADE"),
        nullable=False,
    )
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
    )
    date_of_issue: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    date_of_return: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    book: Mapped["Book"] = relationship(back_populates="receiving_records")
    student: Mapped["Student"] = relationship(back_populates="receiving_records")


PHONE_RE = re.compile(r"^\+7\(9\d{2}\)-\d{3}-\d{2}-\d{2}$")