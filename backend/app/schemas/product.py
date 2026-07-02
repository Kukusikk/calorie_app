from pydantic import BaseModel
from typing import Optional

class ProductCreate(BaseModel):
    name: str
    protein: float
    fat: float
    carbs: float
    calories: float

class ProductResponse(BaseModel):
    id: int
    name: str
    protein: float
    fat: float
    carbs: float
    calories: float
    
    class Config:
        from_attributes = True
