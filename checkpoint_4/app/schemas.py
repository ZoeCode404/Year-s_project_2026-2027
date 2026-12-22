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

class JWTOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class PredictIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    smiles: str

class HspOut(BaseModel):
    delta_D: float
    delta_P: float
    delta_H: float

class PredictOut(BaseModel):
    prediction_id: int
    smiles: str
    hsp: HspOut
