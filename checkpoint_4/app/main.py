from fastapi import FastAPI
from app.routers import info, health, users, auth


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     global pipeline
#     with open("ml_models.pkl", "rb") as file_model:
#         pipeline = pickle.load(file_model)
#     app.state.model = MLModel(pipeline)
#     yield

app = FastAPI(
    title="HSP Predictor",
    version="1.0",
    description="Сервис по предсказанию параметров растворимости Хансена"
)

#Информация о сервисе
app.include_router(info.router)

#Helthcheck
app.include_router(health.router)

#Информация о пользователях
app.include_router(users.router)

#Авторизация
app.include_router(auth.router)









