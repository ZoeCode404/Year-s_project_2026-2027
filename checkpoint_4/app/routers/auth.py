
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from datetime import UTC, datetime, timedelta
import jwt
import os
from sqlalchemy import select

from app.db import AsyncSession, get_session
from app.models import User


pwd = PasswordHash.recommended()
SECRET = os.environ["JWT_SECRET"]
ALGO = "HS256"


router = APIRouter(tags=["Authorization"])

async def get_by_email(db: AsyncSession, email: str) -> User | None:
    return await db.scalar(select(User).where(User.email == email))

def make_token(sub: str) -> str:
    exp = datetime.now(UTC) + timedelta(minutes=30)
    return jwt.encode({"sub": sub, "exp": exp}, SECRET, algorithm=ALGO)

oauth2 = OAuth2PasswordBearer(tokenUrl="login")

@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends(),
                db: AsyncSession = Depends(get_session)):
    user = await get_by_email(db, form.username)
    if not user or not pwd.verify(form.password, user.hashed_password):
        raise HTTPException(401, 'Bad credetials')
    return {'access_token': make_token(user.email), "token_type": "bearer"}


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

@router.get("/me")
async def me(user: User = Depends(current_user)):
    return {"email": user.email, "name": user.name}