from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from app.schemas.user import UserResponse

# Схема для создания рецепта
class RecipeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    open: bool = False
    products: List[dict] = Field(..., min_items=1)

# Схема для ответа с рецептом
class RecipeResponse(BaseModel):
    id: int
    name: str
    open: bool
    user_id: int
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Схема для публичного ответа с рецептом (для главной страницы)
class RecipePublicResponse(BaseModel):
    id: int
    name: str
    open: bool
    user_id: int
    created_at: Optional[datetime] = None
    per_100g: Optional[Dict[str, float]] = None
    
    class Config:
        from_attributes = True

class RecipeDetailedResponse(BaseModel):
    id: int
    name: str
    open: bool
    user_id: int
    user: Optional[UserResponse] = None
    products: List[dict] = []
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
