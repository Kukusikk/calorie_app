from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    """Простой эндпоинт для проверки, что бекенд жив."""
    return {"status": "ok", "message": "Calorie API is running!"}
