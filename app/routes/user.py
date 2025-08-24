from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import models, database

router = APIRouter(prefix="/user")

@router.get("/{user_id}")
def user_dashboard(user_id: int, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    history = db.query(models.Prediction).filter(models.Prediction.user_id == user_id).all()
    return {"user": user, "history": history}
