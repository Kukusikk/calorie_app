from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.models.product import Product
from app.models.recipe import Recipe
from app.models.recipe_product import RecipeProduct
from app.schemas.user import UserResponse
from app.schemas.recipe import RecipeCreate, RecipeResponse, RecipeDetailedResponse
from app.utils.auth import get_current_user

router = APIRouter()

@router.post("/recipes", response_model=RecipeDetailedResponse, status_code=status.HTTP_201_CREATED)
async def create_recipe(
    recipe_data: RecipeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Создание нового рецепта с продуктами
    """
    # Используем user_id из токена, а не из запроса
    user_id = current_user.id
    
    # Создаём рецепт
    recipe = Recipe(
        name=recipe_data.name,
        open=recipe_data.open,
        user_id=user_id
    )
    db.add(recipe)
    db.flush()  # Чтобы получить id рецепта
    
    # Добавляем продукты в рецепт
    for product_data in recipe_data.products:
        product_id = product_data.get('id')
        weight = product_data.get('weight')
        
        if not product_id or weight is None or weight <= 0:
            continue
        
        # Проверяем, что продукт существует
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            continue
        
        # Создаём связь рецепт-продукт
        recipe_product = RecipeProduct(
            id_product=product_id,
            id_recipe=recipe.id,
            weight=weight
        )
        db.add(recipe_product)
    
    db.commit()
    db.refresh(recipe)
    
    # Формируем ответ с продуктами
    recipe_products = db.query(RecipeProduct).filter(
        RecipeProduct.id_recipe == recipe.id
    ).all()
    
    products_list = []
    for rp in recipe_products:
        product = db.query(Product).filter(Product.id == rp.id_product).first()
        if product:
            products_list.append({
                "id": product.id,
                "name": product.name,
                "weight": rp.weight
            })
    
    return RecipeDetailedResponse(
        id=recipe.id,
        name=recipe.name,
        open=recipe.open,
        user_id=recipe.user_id,
        user=UserResponse.model_validate(user),
        products=products_list
    )

@router.get("/recipes", response_model=List[RecipeResponse])
async def get_recipes(
    db: Session = Depends(get_db)
):
    """
    Получение списка всех рецептов
    """
    recipes = db.query(Recipe).all()
    return recipes
