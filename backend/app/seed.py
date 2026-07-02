"""
Сиды для заполнения базы данных тестовыми данными.
Запустить: docker exec calorie-backend-dev python3 /app/app/seed.py
"""
from app.database import SessionLocal
from app.models.user import User
from app.models.product import Product
from app.models.recipe import Recipe
from app.models.recipe_product import RecipeProduct
from app.utils.auth import get_password_hash

def seed():
    db = SessionLocal()
    
    try:
        # Очищаем данные (опционально, закомментируй если не нужно)
        # db.query(RecipeProduct).delete()
        # db.query(Recipe).delete()
        # db.query(Product).delete()
        # db.query(User).delete()
        # db.commit()
        
        # ========== ПОЛЬЗОВАТЕЛИ ==========
        users = [
            User(
                email="user1@example.com",
                hashed_password=get_password_hash("password123")
            ),
            User(
                email="user2@example.com",
                hashed_password=get_password_hash("password123")
            ),
        ]
        db.add_all(users)
        db.commit()
        
        print(f"Создано пользователей: {len(users)}")
        for user in users:
            print(f"  - {user.email} (id: {user.id})")
        
        # ========== ПРОДУКТЫ ==========
        products_data = [
            {"name": "Куриная грудка", "protein": 23.0, "fat": 1.0, "carbs": 0.0, "calories": 110},
            {"name": "Рис белый", "protein": 7.0, "fat": 0.5, "carbs": 28.0, "calories": 130},
            {"name": "Молоко 3.2%", "protein": 2.8, "fat": 3.2, "carbs": 4.7, "calories": 52},
            {"name": "Яйцо куриное", "protein": 13.0, "fat": 11.0, "carbs": 0.7, "calories": 155},
            {"name": "Гречка", "protein": 12.6, "fat": 3.3, "carbs": 62.1, "calories": 313},
            {"name": "Овсянка", "protein": 12.3, "fat": 6.1, "carbs": 59.5, "calories": 342},
            {"name": "Творог 5%", "protein": 17.0, "fat": 5.0, "carbs": 1.8, "calories": 121},
            {"name": "Хлеб белый", "protein": 7.5, "fat": 3.3, "carbs": 49.0, "calories": 265},
            {"name": "Картофель", "protein": 2.0, "fat": 0.1, "carbs": 20.0, "calories": 82},
            {"name": "Морковь", "protein": 1.3, "fat": 0.1, "carbs": 7.0, "calories": 32},
            {"name": "Яблоко", "protein": 0.4, "fat": 0.2, "carbs": 11.3, "calories": 47},
            {"name": "Банан", "protein": 1.5, "fat": 0.2, "carbs": 21.0, "calories": 96},
            {"name": "Огурец", "protein": 0.8, "fat": 0.1, "carbs": 2.8, "calories": 12},
            {"name": "Помидор", "protein": 0.6, "fat": 0.2, "carbs": 3.7, "calories": 18},
            {"name": "Свинина", "protein": 19.0, "fat": 11.0, "carbs": 0.0, "calories": 190},
        ]
        
        products = [Product(**data) for data in products_data]
        db.add_all(products)
        db.commit()
        
        print(f"\nСоздано продуктов: {len(products)}")
        for product in products:
            print(f"  - {product.name} (id: {product.id})")
        
        # ========== РЕЦЕПТЫ ==========
        
        # Рецепт 1: Завтрак (открытый, пользователь 1)
        recipe1 = Recipe(
            name="Овсянка с бананом",
            open=True,
            user_id=users[0].id
        )
        db.add(recipe1)
        db.flush()
        
        # Продукты для рецепта 1
        recipe1_products = [
            RecipeProduct(id_product=products[5].id, id_recipe=recipe1.id, weight=100),  # Овсянка 100г
            RecipeProduct(id_product=products[11].id, id_recipe=recipe1.id, weight=120),   # Банан 120г
            RecipeProduct(id_product=products[2].id, id_recipe=recipe1.id, weight=200),    # Молоко 200г
        ]
        db.add_all(recipe1_products)
        
        # Рецепт 2: Обед (закрытый, пользователь 1)
        recipe2 = Recipe(
            name="Курица с рисом и овощами",
            open=False,
            user_id=users[0].id
        )
        db.add(recipe2)
        db.flush()
        
        # Продукты для рецепта 2
        recipe2_products = [
            RecipeProduct(id_product=products[0].id, id_recipe=recipe2.id, weight=200),    # Куриная грудка 200г
            RecipeProduct(id_product=products[1].id, id_recipe=recipe2.id, weight=150),    # Рис 150г
            RecipeProduct(id_product=products[8].id, id_recipe=recipe2.id, weight=100),    # Картофель 100г
            RecipeProduct(id_product=products[9].id, id_recipe=recipe2.id, weight=80),     # Морковь 80г
            RecipeProduct(id_product=products[12].id, id_recipe=recipe2.id, weight=100),   # Огурец 100г
        ]
        db.add_all(recipe2_products)
        
        # Рецепт 3: Ужин (открытый, пользователь 2)
        recipe3 = Recipe(
            name="Творожная запеканка",
            open=True,
            user_id=users[1].id
        )
        db.add(recipe3)
        db.flush()
        
        # Продукты для рецепта 3
        recipe3_products = [
            RecipeProduct(id_product=products[6].id, id_recipe=recipe3.id, weight=300),    # Творог 300г
            RecipeProduct(id_product=products[3].id, id_recipe=recipe3.id, weight=2),      # Яйца 2 шт
            RecipeProduct(id_product=products[10].id, id_recipe=recipe3.id, weight=150),   # Яблоко 150г
            RecipeProduct(id_product=products[7].id, id_recipe=recipe3.id, weight=50),     # Хлеб 50г
        ]
        db.add_all(recipe3_products)
        
        # Рецепт 4: Перекус (закрытый, пользователь 2)
        recipe4 = Recipe(
            name="Свинина с гречкой",
            open=False,
            user_id=users[1].id
        )
        db.add(recipe4)
        db.flush()
        
        # Продукты для рецепта 4
        recipe4_products = [
            RecipeProduct(id_product=products[14].id, id_recipe=recipe4.id, weight=250),   # Свинина 250г
            RecipeProduct(id_product=products[4].id, id_recipe=recipe4.id, weight=200),    # Гречка 200г
            RecipeProduct(id_product=products[13].id, id_recipe=recipe4.id, weight=100),   # Помидор 100г
        ]
        db.add_all(recipe4_products)
        
        db.commit()
        
        print(f"\nСоздано рецептов: 4")
        print(f"  - {recipe1.name} (открытый, пользователь: {users[0].email})")
        print(f"  - {recipe2.name} (закрытый, пользователь: {users[0].email})")
        print(f"  - {recipe3.name} (открытый, пользователь: {users[1].email})")
        print(f"  - {recipe4.name} (закрытый, пользователь: {users[1].email})")
        
        print("\n✅ Сиды применены успешно!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed()
