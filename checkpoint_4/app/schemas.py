from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Literal

class InfoOut(BaseModel):
    service: str
    version: str
    description: str
    model: str
    author: str

class HealthOut(BaseModel):
    db_status: Literal["ok", "fail"]
    cache_status: Literal["ok", "fail"]


class UserIn(BaseModel):
    email: EmailStr
    name: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    name: str


class UserUpdate(BaseModel):
    name: str


class PredictIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    smiles: str = Field(..., min_length=1, max_length=512)

class HspOut(BaseModel):
    delta_D: float
    delat_P: float
    delta_H: float

class PredictOut(BaseModel):
    prediction_id: int
    smiles: str
    hsp: HspOut
    model_version: str
