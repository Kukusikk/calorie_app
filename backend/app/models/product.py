from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    protein = Column(Float, nullable=False, default=0)  # белки
    fat = Column(Float, nullable=False, default=0)  # жиры
    carbs = Column(Float, nullable=False, default=0)  # углеводы
    calories = Column(Float, nullable=False, default=0)  # калорийность
