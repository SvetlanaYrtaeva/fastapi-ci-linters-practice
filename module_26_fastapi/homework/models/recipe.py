"""
Модель Recipe для базы данных.

Хранит информацию о рецепте блюда:
- название
- время приготовления
- ингредиенты
- описание
- количество просмотров
"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Recipe(Base):
    """
    Модель рецепта блюда.

    Attributes:
        id: Уникальный идентификатор рецепта (автоматический).
        title: Название блюда (обязательное, уникальное).
        cooking_time_minutes: Время приготовления в минутах (обязательное).
        ingredients: Список ингредиентов (текстовое поле, JSON формат).
        description: Текстовое описание рецепта (обязательное).
        views: Количество просмотров детальной страницы рецепта.
        created_at: Дата и время создания рецепта.
        updated_at: Дата и время последнего обновления.
    """

    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True,
        comment="Уникальный идентификатор рецепта"
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Название блюда"
    )

    cooking_time_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Время приготовления в минутах"
    )

    ingredients: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Список ингредиентов (JSON формат или перечисление через запятую)"
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Текстовое описание рецепта"
    )

    views: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        index=True,
        comment="Количество просмотров детальной страницы рецепта"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
        comment="Дата и время создания рецепта"
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="Дата и время последнего обновления"
    )

    def __repr__(self) -> str:
        return f"<Recipe(id={self.id}, title='{self.title}', views={self.views})>"