from fastapi import APIRouter, Depends, Form
from sqlalchemy.orm import Session
from app import database, models
from app.utils import ml_model
import json

router = APIRouter(prefix="/laptop")

@router.post("/predict/{user_id}")
def predict(user_id: int, features: str = Form(...), db: Session = Depends(database.get_db)):
    features_dict = json.loads(features)
    price = ml_model.predict_price("laptop", features_dict)
    prediction = models.Prediction(user_id=user_id, model_type="laptop", features=features, predicted_price=price)
    db.add(prediction)
    db.commit()
    return {"predicted_price": price}

@router.get("/history/{user_id}")
def history(user_id: int, db: Session = Depends(database.get_db)):
    return db.query(models.Prediction).filter(models.Prediction.user_id == user_id, models.Prediction.model_type == "laptop").all()
