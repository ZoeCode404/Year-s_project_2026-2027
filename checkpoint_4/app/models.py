from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Float, ForeignKey, DateTime, func
DateTime
from datetime import datetime

class Base(DeclarativeBase):
    pass

#Таблица ползователей
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    hashed_password: Mapped[str]

#Таблица предсказанных значений
class Prediction(Base):
    __tablename__ = "predictions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    smiles: Mapped[str] = mapped_column(String(512))
    delta_D: Mapped[float] = mapped_column(Float)
    delta_P: Mapped[float] = mapped_column(Float)
    delta_H: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())