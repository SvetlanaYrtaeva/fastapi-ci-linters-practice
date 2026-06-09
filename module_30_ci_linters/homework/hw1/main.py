from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="FastAPI Practical Assignment",
    description="FastAPI project with CI/CD and linters",
    version="1.0.0",
)


class Item(BaseModel):
    name: str
    price: float
    description: Optional[str] = None


class ItemResponse(BaseModel):
    id: int
    name: str
    price: float
    description: Optional[str] = None


items_db: Dict[int, Item] = {}
item_id_counter: int = 0


@app.get("/", response_model=Dict[str, str])
def read_root() -> Dict[str, str]:
    """Главная страница API"""
    return {"message": "Welcome to FastAPI API"}


@app.get("/items/{item_id}", response_model=ItemResponse)
def read_item(item_id: int) -> ItemResponse:
    """Получить товар по ID"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")

    item = items_db[item_id]
    return ItemResponse(id=item_id, **item.model_dump())


@app.post("/items/", response_model=ItemResponse, status_code=201)
def create_item(item: Item) -> ItemResponse:
    """Создать новый товар"""
    global item_id_counter
    item_id_counter += 1

    items_db[item_id_counter] = item
    return ItemResponse(id=item_id_counter, **item.model_dump())


@app.get("/items/", response_model=List[ItemResponse])
def read_items(skip: int = 0, limit: int = 100) -> List[ItemResponse]:
    """Получить список товаров"""
    items_list = list(items_db.items())[skip : skip + limit]
    result: List[ItemResponse] = [
        ItemResponse(id=item_id, **item.model_dump()) for item_id, item in items_list
    ]
    return result


@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: Item) -> ItemResponse:
    """Обновить товар"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")

    items_db[item_id] = item
    return ItemResponse(id=item_id, **item.model_dump())


@app.delete("/items/{item_id}", response_model=Dict[str, str])
def delete_item(item_id: int) -> Dict[str, str]:
    """Удалить товар"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")

    del items_db[item_id]
    return {"message": f"Item {item_id} deleted successfully"}
