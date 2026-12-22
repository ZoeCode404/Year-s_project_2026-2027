from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db import get_session
from app.schemas import HealthOut

#Маршрут /Health - проверяет работоспособность сервиса, в случае успеха возвращает "ok", инчае "fail"
router = APIRouter(tags=["Health"])

@router.get("/health", response_model=HealthOut, summary="Проверка работоспособности сервиса")
async def health(db: AsyncSession = Depends(get_session)) -> HealthOut:
    #Проверка работоспособности БД
    try:
        await db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "fail"

    return HealthOut(
        db_status=db_status
    )