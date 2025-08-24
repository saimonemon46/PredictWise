from fastapi import APIRouter, Depends, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app import models, database, auth

router = APIRouter()

@router.post("/signup")
def signup(email: str = Form(...), password: str = Form(...), name: str = Form(...), db: Session = Depends(database.get_db)):
    hashed = auth.hash_password(password)
    user = models.User(email=email, password=hashed, name=name)
    db.add(user)
    db.commit()
    return RedirectResponse(url="/login", status_code=303)

@router.post("/login")
def login(email: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db)):
    admin = db.query(models.Admin).filter(models.Admin.email == email).first()
    user = db.query(models.User).filter(models.User.email == email).first()

    if admin and auth.verify_password(password, admin.password):
        return RedirectResponse("/admin", status_code=303)
    elif user and auth.verify_password(password, user.password):
        return RedirectResponse(f"/user/{user.id}", status_code=303)
    else:
        return {"error": "Invalid credentials"}
