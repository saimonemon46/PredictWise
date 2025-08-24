from pydantic import BaseModel
from typing import Optional, Dict

class UserCreate(BaseModel):
    email: str
    password: str
    name: Optional[str]

class UserLogin(BaseModel):
    email: str
    password: str

class PredictionCreate(BaseModel):
    model_type: str
    features: Dict
