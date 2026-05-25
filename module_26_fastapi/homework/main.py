from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from routers import recipes


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Кулинарная книга API",
    description="""
## Описание сервиса

Сервис для управления рецептами блюд. Позволяет:
- Просматривать список всех рецептов
- Получать детальную информацию о конкретном рецепте
- Создавать новые рецепты

### Экраны для фронтенда:

**Экран 1: Список рецептов**
- Таблица со всеми рецептами
- Поля: название, количество просмотров, время приготовления (мин)
- Сортировка: по просмотрам (убывание), затем по времени приготовления (возрастание)

**Экран 2: Детальная информация**
- Название блюда
- Время приготовления
- Список ингредиентов
- Текстовое описание
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipes.router, prefix="/api", tags=["рецепты"])


@app.get("/", tags=["здоровье"])
async def root():
    return {"status": "ok", "message": "Кулинарная книга API работает"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)