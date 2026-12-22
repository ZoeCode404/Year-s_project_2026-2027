from fastapi import APIRouter, Depends, HTTPException, Request

from app.schemas import PredictIn, PredictOut, HspOut
from app.routers.auth import current_user
from model.ml import MLModel
from app.db import get_session, AsyncSession
from app.models import Prediction

def get_model_sevice(request: Request):
    return request.app.state.model

#Маршрут с предсказанием параметров растворимсоти Хансена
router = APIRouter(tags=["Prediction"])

@router.post("/predict", response_model=PredictOut, summary="Предсказание параметров растворимости Хансена")
async def predict(smiles: PredictIn, user = Depends(current_user), model: MLModel = Depends(get_model_sevice), db: AsyncSession = Depends(get_session)) -> PredictOut:
    try:
        delta_D, delta_P, delta_H = model.predict(smiles.smiles)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    record = Prediction(user_id=user.id, smiles=smiles.smiles, delta_D=delta_D, delta_P=delta_P, delta_H=delta_H)
    db.add(record)
    await db.commit()

    return PredictOut(prediction_id=record.id, smiles=smiles.smiles, hsp=HspOut(delta_D=delta_D, delta_P=delta_P, delta_H=delta_H))
