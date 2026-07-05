from pydantic import BaseModel, Field
from typing import List, Optional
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

class RecipeDetailedResponse(BaseModel):
    id: int
    name: str
    open: bool
    user_id: int
    user: Optional[UserResponse] = None
    products: List[dict] = []
    
    class Config:
        from_attributes = True
