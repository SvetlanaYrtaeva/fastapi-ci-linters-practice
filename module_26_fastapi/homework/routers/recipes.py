from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db_session
from models.recipe import Recipe
from schemas.recipe import (
    RecipeCreate, RecipeUpdate, RecipeResponse, RecipeListResponse, RecipeListItem
)

router = APIRouter(prefix="/recipes", tags=["рецепты"])


@router.get("/", response_model=RecipeListResponse, summary="Получить список всех рецептов")
async def get_recipes(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=100),
        db: AsyncSession = Depends(get_db_session),
) -> RecipeListResponse:
    total_result = await db.execute(select(Recipe).count())
    total = total_result.scalar()

    result = await db.execute(
        select(Recipe)
        .order_by(Recipe.views.desc(), Recipe.cooking_time_minutes.asc())
        .offset(skip)
        .limit(limit)
    )
    recipes = result.scalars().all()

    recipes_list = [
        RecipeListItem(id=r.id, title=r.title, views=r.views, cooking_time_minutes=r.cooking_time_minutes)
        for r in recipes
    ]

    return RecipeListResponse(recipes=recipes_list, total=total)


@router.get("/{recipe_id}", response_model=RecipeResponse, summary="Получить детальную информацию о рецепте")
async def get_recipe(
        recipe_id: int,
        db: AsyncSession = Depends(get_db_session),
) -> RecipeResponse:
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()

    if recipe is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Рецепт с ID {recipe_id} не найден")

    recipe.views += 1
    await db.commit()
    await db.refresh(recipe)

    return RecipeResponse(
        id=recipe.id, title=recipe.title, cooking_time_minutes=recipe.cooking_time_minutes,
        ingredients=recipe.ingredients, description=recipe.description,
        views=recipe.views, created_at=recipe.created_at, updated_at=recipe.updated_at
    )


@router.post("/", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED, summary="Создать новый рецепт")
async def create_recipe(
        recipe_data: RecipeCreate,
        db: AsyncSession = Depends(get_db_session),
) -> RecipeResponse:
    result = await db.execute(select(Recipe).where(Recipe.title == recipe_data.title))
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Рецепт с названием '{recipe_data.title}' уже существует")

    new_recipe = Recipe(
        title=recipe_data.title, cooking_time_minutes=recipe_data.cooking_time_minutes,
        ingredients=recipe_data.ingredients, description=recipe_data.description, views=0
    )

    db.add(new_recipe)
    await db.commit()
    await db.refresh(new_recipe)

    return RecipeResponse(
        id=new_recipe.id, title=new_recipe.title, cooking_time_minutes=new_recipe.cooking_time_minutes,
        ingredients=new_recipe.ingredients, description=new_recipe.description,
        views=new_recipe.views, created_at=new_recipe.created_at, updated_at=new_recipe.updated_at
    )