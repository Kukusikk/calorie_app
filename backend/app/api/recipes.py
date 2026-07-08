from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.models.product import Product
from app.models.recipe import Recipe
from app.models.recipe_product import RecipeProduct
from app.schemas.user import UserResponse
from app.schemas.recipe import RecipeCreate, RecipeResponse, RecipeDetailedResponse, RecipePublicResponse
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

router = APIRouter()
security = HTTPBearer()

@router.post("/recipes", response_model=RecipeDetailedResponse, status_code=status.HTTP_201_CREATED)
async def create_recipe(
    recipe_data: RecipeCreate,
    db: Session = Depends(get_db),
    credentials = Depends(security)
):
    """
    Создание нового рецепта с продуктами
    """
    from app.utils.auth import get_token_payload
    from app.models.user import User
    
    # Получаем email из токена
    try:
        payload = get_token_payload(credentials)
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )
    except HTTPException:
        raise
    
    # Находим пользователя в базе
    current_user = db.query(User).filter(User.email == email).first()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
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
        user=UserResponse.model_validate(current_user),
        products=products_list
    )

@router.get("/recipes", response_model=List[RecipePublicResponse])
async def get_public_recipes(
    db: Session = Depends(get_db),
    credentials = Depends(security)
):
    """
    Получение списка публичных рецептов (open=True) + рецептов текущего пользователя
    """
    from app.utils.auth import get_token_payload
    from app.models.user import User
    
    # Получаем email из токена
    try:
        payload = get_token_payload(credentials)
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )
    except HTTPException:
        raise
    
    # Находим пользователя в базе
    current_user = db.query(User).filter(User.email == email).first()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Получаем все рецепты: открытые ИЛИ принадлежащие текущему пользователю
    recipes = db.query(Recipe).filter(
        (Recipe.open == True) | (Recipe.user_id == current_user.id)
    ).all()
    
    # Для каждого рецепта считаем БЖУ на 100г
    result = []
    for recipe in recipes:
        recipe_products = db.query(RecipeProduct).filter(
            RecipeProduct.id_recipe == recipe.id
        ).all()
        
        total_weight = 0
        total_protein = 0
        total_fat = 0
        total_carbs = 0
        total_calories = 0
        
        for rp in recipe_products:
            product = db.query(Product).filter(Product.id == rp.id_product).first()
            if product:
                weight = rp.weight
                factor = weight / 100
                total_weight += weight
                total_protein += product.protein * factor
                total_fat += product.fat * factor
                total_carbs += product.carbs * factor
                total_calories += product.calories * factor
        
        # БЖУ на 100г готового блюда
        per_100g = {}
        if total_weight > 0:
            per_100g = {
                "protein": round(total_protein / total_weight * 100, 1),
                "fat": round(total_fat / total_weight * 100, 1),
                "carbs": round(total_carbs / total_weight * 100, 1),
                "calories": round(total_calories / total_weight * 100, 1)
            }
        
        result.append(RecipePublicResponse(
            id=recipe.id,
            name=recipe.name,
            open=recipe.open,
            user_id=recipe.user_id,
            created_at=recipe.created_at,
            per_100g=per_100g
        ))
    
    return result

@router.get("/recipes/{recipe_id}", response_model=RecipeDetailedResponse)
async def get_recipe(
    recipe_id: int,
    db: Session = Depends(get_db),
    credentials = Depends(security)
):
    """
    Получение деталей конкретного рецепта
    """
    from app.utils.auth import get_token_payload
    from app.models.user import User
    
    # Получаем email из токена
    try:
        payload = get_token_payload(credentials)
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )
    except HTTPException:
        raise
    
    # Находим пользователя в базе
    current_user = db.query(User).filter(User.email == email).first()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    recipe = db.query(Recipe).filter(
        Recipe.id == recipe_id,
        (Recipe.open == True) | (Recipe.user_id == current_user.id)
    ).first()
    
    if not recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Рецепт не найден"
        )
    
    # Получаем продукты рецепта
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
                "weight": rp.weight,
                "protein_per_100": product.protein,
                "fat_per_100": product.fat,
                "carbs_per_100": product.carbs,
                "calories_per_100": product.calories
            })
    
    return RecipeDetailedResponse(
        id=recipe.id,
        name=recipe.name,
        open=recipe.open,
        user_id=recipe.user_id,
        created_at=recipe.created_at,
        user=UserResponse.model_validate(current_user),
        products=products_list
    )
