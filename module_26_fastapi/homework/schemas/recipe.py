"""
Pydantic схемы для валидации и сериализации данных рецептов.

Эти схемы используются для:
- Валидации входящих данных (request body)
- Форматирования исходящих данных (response)
- Автоматической документации OpenAPI
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class RecipeBase(BaseModel):
    """
    Базовая схема для рецепта (общие поля).

    Attributes:
        title: Название блюда (2-255 символов).
        cooking_time_minutes: Время приготовления в минутах (1-1440).
        ingredients: Список ингредиентов.
        description: Текстовое описание рецепта.
    """

    title: str = Field(
        ...,
        min_length=2,
        max_length=255,
        description="Название блюда",
        examples=["Борщ", "Паста карбонара", "Блины"]
    )

    cooking_time_minutes: int = Field(
        ...,
        ge=1,
        le=1440,
        description="Время приготовления в минутах (от 1 до 1440)",
        examples=[30, 45, 60]
    )

    ingredients: str = Field(
        ...,
        min_length=5,
        description="Список ингредиентов (через запятую или JSON)",
        examples=["свекла 2 шт, капуста 300г, морковь 1 шт, лук 1 шт, картофель 3 шт"]
    )

    description: str = Field(
        ...,
        min_length=10,
        description="Текстовое описание рецепта",
        examples=["Классический русский борщ с мясом и сметаной. Наваристый, яркий и ароматный."]
    )

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Название не может быть пустым')
        return v.strip()


class RecipeCreate(RecipeBase):
    """
    Схема для создания нового рецепта.

    Все поля обязательные. views не передаётся —ставляется сервером.
    """
    pass


class RecipeUpdate(BaseModel):
    """
    Схема для обновления рецепта.

    Все поля опциональные — можно обновлять только часть полей.
    """

    title: Optional[str] = Field(
        None,
        min_length=2,
        max_length=255,
        description="Новое название блюда",
        examples=["Борщ с говядиной"]
    )

    cooking_time_minutes: Optional[int] = Field(
        None,
        ge=1,
        le=1440,
        description="Новое время приготовления в минутах",
        examples=[40]
    )

    ingredients: Optional[str] = Field(
        None,
        min_length=5,
        description="Новый список ингредиентов",
        examples=["свекла 3 шт, капуста 400г, говядина 500г"]
    )

    description: Optional[str] = Field(
        None,
        min_length=10,
        description="Новое текстовое описание",
        examples=["Борщ с говядиной — насыщенный и сытный суп."]
    )


class RecipeResponse(RecipeBase):
    """
    Схема ответа для рецепта (полная информация).

    Используется для детального экрана рецепта.

    Attributes:
        id: ID рецепта.
        views: Количество просмотров.
        created_at: Дата создания.
        updated_at: Дата обновления.
    """

    id: int = Field(..., description="Уникальный идентификатор рецепта", examples=[1])
    views: int = Field(..., description="Количество просмотров", examples=[150])
    created_at: datetime = Field(..., description="Дата создания рецепта")
    updated_at: datetime = Field(..., description="Дата последнего обновления")

    class Config:
        from_attributes = True

class RecipeListItem(BaseModel):
    """
    Схема для списка рецептов (упрощённая информация для таблицы).

    Используется для первого экрана — таблицы со списком рецептов.

    Attributes:
        id: ID рецепта.
        title: Название блюда.
        views: Количество просмотров.
        cooking_time_minutes: Время приготовления в минутах.
    """

    id: int = Field(..., description="Уникальный идентификатор рецепта", examples=[1])
    title: str = Field(..., description="Название блюда", examples=["Борщ"])
    views: int = Field(..., description="Количество просмотров", examples=[150])
    cooking_time_minutes: int = Field(..., description="Время приготовления в минутах", examples=[60])

    class Config:
        from_attributes = True


class RecipeListResponse(BaseModel):
    """
    Схема ответа для списка рецептов.

    Attributes:
        recipes: Список рецептов.
        total: Общее количество рецептов.
    """

    recipes: List[RecipeListItem] = Field(..., description="Список рецептов")
    total: int = Field(..., description="Общее количество рецептов")