from fastapi import APIRouter

from app.schemas import InfoOut

#Маршрут /info - выдает информацию о сервисе, весрию, а также кртакое описание
router = APIRouter(tags=["Info"])

@router.get("/info", response_model=InfoOut, summary="Информация о сервисе")
async def info() -> InfoOut:
    return InfoOut(
        service="HSP Predictor",
        version="1.0",
        description=("Сервис позволяет получить параметры растворимости Хансена. "
        "Пользователю необходимо внести SMILES-формулу соединения и в результате "
        "получить дисперсионную, полярную и водородную компонеты"),
        model="kNeighborsRegressor, работающий на молекулярных дескрипторах RDKit",
        author="Смелов Д.С."
    )