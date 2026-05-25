"""
Тесты для API рецептов.

Запуск тестов:
    pytest tests/test_recipes.py -v

Или с покрытием:
    pytest tests/test_recipes.py -v --cov=.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db_session
from models.recipe import Recipe

# Тестовая база данных (в памяти SQLite)
DATABASE_URL = "sqlite+pysqlite:///:memory:"
engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="function")
async def db_session():
    """Создание тестовой сессии БД."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        yield session
        await session.rollback()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
def client(db_session):
    """Создание тестового клиента FastAPI."""

    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session
    with TestClient(app=app, raise_server_exceptions=True) as client:
        yield client
    app.dependency_overrides.clear()


class TestCreateRecipe:
    """Тесты для POST /api/recipes"""

    def test_create_recipe_success(self, client):
        """Успешное создание рецепта."""
        recipe_data = {
            "title": "Борщ",
            "cooking_time_minutes": 60,
            "ingredients": "свекла 2 шт, капуста 300г, морковь 1 шт",
            "description": "Классический русский борщ"
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Борщ"
        assert data["cooking_time_minutes"] == 60
        assert data["views"] == 0
        assert "id" in data

    def test_create_recipe_duplicate_title(self, client):
        """Повторное создание рецепта с таким же названием."""
        recipe_data = {
            "title": "Борщ",
            "cooking_time_minutes": 60,
            "ingredients": "свекла 2 шт",
            "description": "Классический русский борщ"
        }

        # Создаём первый рецепт
        client.post("/api/recipes", json=recipe_data)

        # Пробуем создать второй с тем же именем
        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 400
        assert "уже существует" in response.json()["detail"]

    def test_create_recipe_invalid_title_too_short(self, client):
        """Слишком короткое название."""
        recipe_data = {
            "title": "А",
            "cooking_time_minutes": 60,
            "ingredients": "свекла 2 шт",
            "description": "Классический русский борщ"
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 422


class TestGetRecipes:
    """Тесты для GET /api/recipes"""

    def test_get_empty_recipes_list(self, client):
        """Получение пустого списка рецептов."""
        response = client.get("/api/recipes")

        assert response.status_code == 200
        data = response.json()
        assert data["recipes"] == []
        assert data["total"] == 0

    def test_get_recipes_sorted_by_views(self, client):
        """Сортировка рецептов по просмотрам (убывание)."""
        # Создаём рецепты с разным количеством просмотров
        recipes = [
            {"title": "Паста", "cooking_time_minutes": 30,
             "ingredients": "паста, сыр", "description": "Быстрая паста"},
            {"title": "Борщ", "cooking_time_minutes": 60,
             "ingredients": "свекла, капуста", "description": "Борщ"},
            {"title": "Блины", "cooking_time_minutes": 40,
             "ingredients": "мука, молоко", "description": "Блины"},
        ]

        # Создаём и вручную устанавливаем views
        for i, r in enumerate(recipes):
            client.post("/api/recipes", json=r)

        # Обновляем views напрямую через БД
        from sqlalchemy import update
        async def set_views():
            async with AsyncSessionLocal() as session:
                await session.execute(
                    update(Recipe).where(Recipe.title == "Паста").values(views=150)
                )
                await session.execute(
                    update(Recipe).where(Recipe.title == "Блины").values(views=100)
                )
                await session.execute(
                    update(Recipe).where(Recipe.title == "Борщ").values(views=50)
                )
                await session.commit()

        import asyncio
        asyncio.run(set_views())

        response = client.get("/api/recipes")
        data = response.json()

        # Проверка сортировки: Паста (150) → Блины (100) → Борщ (50)
        titles = [r["title"] for r in data["recipes"]]
        assert titles[0] == "Паста"
        assert titles[1] == "Блины"
        assert titles[2] == "Борщ"


class TestGetRecipeById:
    """Тесты для GET /api/recipes/{recipe_id}"""

    def test_get_recipe_exists(self, client):
        """Получение существующего рецепта."""
        recipe_data = {
            "title": "Борщ",
            "cooking_time_minutes": 60,
            "ingredients": "свекла 2 шт, капуста 300г",
            "description": "Классический русский борщ"
        }

        create_response = client.post("/api/recipes", json=recipe_data)
        recipe_id = create_response.json()["id"]

        response = client.get(f"/api/recipes/{recipe_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Борщ"
        assert data["views"] == 1  # Просмотр увеличился

    def test_get_recipe_not_exists(self, client):
        """Получение несуществующего рецепта."""
        response = client.get("/api/recipes/9999")

        assert response.status_code == 404
        assert "не найден" in response.json()["detail"]


class TestViewsIncrement:
    """Тесты для увеличения счётчика просмотров."""

    def test_views_increment_on_get(self, client):
        """Проверка увеличения views при каждом GET запросе."""
        recipe_data = {
            "title": "Борщ",
            "cooking_time_minutes": 60,
            "ingredients": "свекла 2 шт",
            "description": "Классический русский борщ"
        }

        create_response = client.post("/api/recipes", json=recipe_data)
        recipe_id = create_response.json()["id"]

        response1 = client.get(f"/api/recipes/{recipe_id}")
        views1 = response1.json()["views"]

        response2 = client.get(f"/api/recipes/{recipe_id}")
        views2 = response2.json()["views"]

        assert views2 == views1 + 1