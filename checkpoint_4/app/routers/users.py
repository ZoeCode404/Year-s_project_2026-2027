from fastapi import APIRouter, Depends, HTTPException
from app.schemas import UserIn, UserOut, UserUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.db import get_session
from app.models import User
from app.routers.auth import pwd

#Маршрут с созданием пользователя, а также с изменением/получением имени пользователя
router = APIRouter(prefix="/users", tags=["Users"])

#Создание пользователя
@router.post("", response_model=UserOut, status_code=201, summary="Создание пользователя")
async def create_user(data: UserIn, db: AsyncSession = Depends(get_session)) -> UserOut:
    user = User(email=data.email, name=data.name, hashed_password=pwd.hash(data.password))
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(409, "Email already registered")
    return user

#Получение имени пользователя
@router.get("/{uid}", response_model=UserOut, summary="Получение имени пользователя")
async def read_user(uid: int, db: AsyncSession = Depends(get_session)) -> UserOut:
    user = await db.get(User, uid)
    if user is None:
        raise HTTPException(404, "Not found")
    return user

#Изменение имени пользователя
@router.patch("/{uid}", response_model=UserOut, summary="Изменение имени пользователя")
async def update_user(uid: int, data: UserUpdate, db: AsyncSession = Depends(get_session)) -> UserOut:
    user = await db.get(User, uid)
    if user is None:
        raise HTTPException(404, "Not found")
    user.name = data.name
    await db.commit()
    return user