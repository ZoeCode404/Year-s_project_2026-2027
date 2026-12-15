from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
import json
import jwt
import pickle

from contextlib import asynccontextmanager
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import text, select
from app.auth import ALGO, SECRET, make_token

from app.schemas import InfoOut, HealthOut, UserIn, UserOut, UserUpdate, PredictIn, PredictOut
from app.models import User
from app.auth import pwd
from app.db import get_session
from app.cache import redis
from app.ml import MLModel


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pipeline
    with open("ml_models.pkl", "rb") as file_model:
        pipeline = pickle.load(file_model)
    app.state.model = MLModel(pipeline)
    yield

app = FastAPI(
    title="HSP Predictor",
    version="1.0",
    description="Сервис по предсказанию параметров растворимости Хансена",
    lifespan=lifespan    
)

#Информация о сервисе
@app.get("/info", response_model=InfoOut, summary="Информация о сервисе")
async def info():
    return InfoOut(
        service="HSP Predictor",
        version="1.0",
        description=("Сервис позволяет получить параметры растворимости Хансена. "
        "Пользователю необходимо внести SMILES-формулу соединения и в результате "
        "получить дисперсионную, полярную и водородную компонеты"),
        model="kNeighborsRegressor",
        author="Смелов Д.С."
    )

#Helthcheck
@app.get("/health", response_model=HealthOut, summary="Проверка работоспособности сервиса")
async def health(db: AsyncSession = Depends(get_session)):
    #Проверка работоспособности БД
    try:
        await db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "fail"

    #Проверка Redis
    try:
        pong = await redis.ping()
        cache_status = "ok" if pong else 'fail'
    except Exception:
        cache_status = "fail"
    return HealthOut(
        db_status=db_status,
        cache_status=cache_status
    )


@app.post("/users", response_model=UserOut, status_code=201)
async def create_user(data: UserIn, db: AsyncSession = Depends(get_session)):
    user = User(email=data.email, name=data.name,
                hashed_password=pwd.hash(data.password))
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(409, "email already registered")
    return user

@app.get("/users/{uid}", response_model=UserOut)
async def read_user(uid: int, db: AsyncSession = Depends(get_session)):
    user = await db.get(User, uid)
    if user is None:
        raise HTTPException(404, "not found")
    return user

@app.get("/users/{uid}/cached")
async def read_cached(uid: int, db: AsyncSession = Depends(get_session)):
    key = f'user:{uid}'
    if hit := await redis.get(key):
        return json.loads(hit)
    user = await db.get(User, uid)
    if user is None:
        raise HTTPException(404)
    data = {'id': user.id, "name": user.name, "email": user.email}
    await redis.set(key, json.dumps(data), ex=60)
    return data



@app.patch("/users/{uid}", response_model=UserOut)
async def update_user(uid: int, data: UserUpdate,
                      db: AsyncSession = Depends(get_session)):
    user = await db.get(User, uid)
    if user is None:
        raise HTTPException(404, "not found")
    user.name = data.name
    await db.commit()
    await redis.delete(f'user:{uid}')
    return user

async def get_by_email(db: AsyncSession, email: str) -> User | None:
    return await db.scalar(select(User).where(User.email == email))

@app.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends(),
                db: AsyncSession = Depends(get_session)):
    user = await get_by_email(db, form.username)
    if not user or not pwd.verify(form.password, user.hashed_password):
        raise HTTPException(401, 'bad credetials')
    return {'access_token': make_token(user.email), "token_type": "bearer"}

oauth2 = OAuth2PasswordBearer(tokenUrl="login")

async def current_user(token: str = Depends(oauth2),
                       db: AsyncSession = Depends(get_session)) -> User:
    try:
        email = jwt.decode(token, SECRET, algorithms=[ALGO])["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(db, email)
    user = await get_by_email(db, email)
    if user is None:
        raise HTTPException(401, "user not found")
    return user

@app.get("/me")
async def me(user: User = Depends(current_user)):
    return {"email": user.email, "name": user.name}