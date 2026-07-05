from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from datetime import timedelta, datetime
import logging
import os
import uuid
from typing import Optional
from fastapi.security import HTTPBearer

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse
from app.utils.auth import verify_password, get_password_hash, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

router = APIRouter()
security = HTTPBearer()

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "../uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Схема для обновления пользователя
class UserUpdate(BaseModel):
    email: Optional[str] = None
    avatar: Optional[str] = None

@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Регистрация нового пользователя
    """
    # Проверяем, существует ли пользователь
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Создаем нового пользователя
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Создаем токен
    access_token = create_access_token(
        data={"sub": new_user.email, "user_id": new_user.id}
    )
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(new_user)
    )

@router.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    Вход пользователя
    """
    # Ищем пользователя
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Проверяем пароль
    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Создаем токен
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id}
    )
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_data(
    db: Session = Depends(get_db),
    credentials = Depends(security)
):
    """
    Получение данных текущего авторизованного пользователя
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
    
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    return user

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    credentials = Depends(security)
):
    """
    Обновление данных текущего пользователя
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
    
    if user_data.email is not None:
        # Проверяем, не занят ли email другим пользователем
        existing = db.query(User).filter(User.email == user_data.email, User.id != current_user.id).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email уже занят"
            )
        current_user.email = user_data.email
    
    if user_data.avatar is not None:
        current_user.avatar = user_data.avatar
    
    db.commit()
    db.refresh(current_user)
    
    return current_user

@router.post("/logout")
async def logout(user_email: str = None):
    """
    Выход пользователя с логированием
    """
    if user_email:
        logger.info(f"User {user_email} logged out at {datetime.now()}")
    else:
        logger.info(f"Anonymous logout at {datetime.now()}")
    
    return {"message": "Successfully logged out"}

@router.post("/users/{user_id}/avatar", response_model=UserResponse)
async def upload_avatar(
    user_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    credentials = Depends(security)
):
    """
    Загрузка аватара для пользователя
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
    
    # Проверяем, что пользователь существует
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Проверяем, что пользователь загружает свой аватар
    if user.email != email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нельзя загрузить аватар чужого пользователя"
        )
    
    # Проверяем тип файла
    allowed_extensions = [".jpg", ".jpeg", ".png", ".gif", ".webp"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Разрешены только изображения: jpg, png, gif, webp"
        )
    
    # Генерируем уникальное имя файла
    filename = f"{uuid.uuid4()}{file_ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    # Сохраняем файл
    with open(filepath, "wb") as buffer:
        buffer.write(await file.read())
    
    # Обновляем URL аватара в базе
    user.avatar = f"/uploads/{filename}"
    db.commit()
    db.refresh(user)
    
    return UserResponse.model_validate(user)
