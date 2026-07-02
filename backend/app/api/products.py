from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from app.database import get_db
from app.models.product import Product
from app.schemas.product import ProductResponse

router = APIRouter()

@router.get("/products", response_model=List[ProductResponse])
async def get_products(
    name: str = Query(None, description="Фильтр по названию продукта"),
    db: Session = Depends(get_db)
):
    """
    Получение списка продуктов с возможностью фильтрации по названию
    """
    if name:
        products = db.query(Product).filter(func.lower(Product.name).contains(func.lower(name))).all()
    else:
        products = db.query(Product).all()
    
    return products
