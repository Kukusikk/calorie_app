from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    open = Column(Boolean, nullable=False, default=False)

    # Связь с пользователем
    user = relationship("User")
    
    # Связь с продуктами в рецепте
    recipe_products = relationship("RecipeProduct", back_populates="recipe", cascade="all, delete-orphan")
