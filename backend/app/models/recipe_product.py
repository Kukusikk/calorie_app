from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class RecipeProduct(Base):
    __tablename__ = "recipe_products"

    id_product = Column(Integer, ForeignKey('products.id'), primary_key=True)
    id_recipe = Column(Integer, ForeignKey('recipes.id'), primary_key=True)
    weight = Column(Float, nullable=False)

    # Связь с рецептом
    recipe = relationship("Recipe", back_populates="recipe_products")
    
    # Связь с продуктом
    product = relationship("Product")
