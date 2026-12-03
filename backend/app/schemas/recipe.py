from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.user import UserResponse


# Схема для создания рецепта
class RecipeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    open: bool = False
    products: list[dict] = Field(..., min_items=1)

# Схема для ответа с рецептом
class RecipeResponse(BaseModel):
    id: int
    name: str
    open: bool
    user_id: int
    created_at: datetime | None = None

    class Config:
        from_attributes = True

# Схема для публичного ответа с рецептом (для главной страницы)
class RecipePublicResponse(BaseModel):
    id: int
    name: str
    open: bool
    user_id: int
    created_at: datetime | None = None
    per_100g: dict[str, float] | None = None

    class Config:
        from_attributes = True

class RecipeDetailedResponse(BaseModel):
    id: int
    name: str
    open: bool
    user_id: int
    user: UserResponse | None = None
    products: list[dict] = []
    created_at: datetime | None = None

    class Config:
        from_attributes = True
