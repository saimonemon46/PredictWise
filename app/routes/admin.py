from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import models, database

router = APIRouter(prefix="/admin")

@router.get("/")
def admin_dashboard(db: Session = Depends(database.get_db)):
    users = db.query(models.User).all()
    predictions = db.query(models.Prediction).all()
    return {"users": users, "predictions": predictions}

@router.delete("/user/{user_id}")
def delete_user(user_id: int, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
        return {"message": "User deleted"}
    return {"error": "User not found"}
