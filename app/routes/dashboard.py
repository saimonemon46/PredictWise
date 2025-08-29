from fastapi import APIRouter, Depends, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import Session, select
from app.database import engine, get_db
from app.models import Admin, User
from app.auth import get_current_account  # unified dependency
from fastapi.templating import Jinja2Templates
from app.utils.ml_model import lapData, carData
from passlib.context import CryptContext
from sqlalchemy import text



router = APIRouter()
templates = Jinja2Templates(directory="templates")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


##### Dashboard #####

@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, current_account: User = Depends(get_current_account)):
    if current_account.role not in ["user", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden")

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "account": current_account,
        "is_admin": current_account.role == "admin",
        "is_user": current_account.role == "user"
    })




#### Profile ######
@router.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request, current_account: User = Depends(get_current_account)):
    if current_account.role not in ["user", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden")

    return templates.TemplateResponse("profile.html", {
        "request": request,
        "account": current_account,
        "is_admin": current_account.role == "admin",
        "is_user": current_account.role == "user"
    })


### Update Profile ######

@router.post("/profile/update")
def update_profile(
    name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
    current_account: User = Depends(get_current_account)
):
    if current_account.role not in ["user", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden")

    current_account.name = name
    current_account.email = email
    db.add(current_account)
    db.commit()
    db.refresh(current_account)

    # Redirect based on role
    return RedirectResponse("/dashboard", status_code=303)


#### Update password ######
@router.post("/profile/update_password")
def update_password(
    current_password: str = Form(...),
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
    current_account: User = Depends(get_current_account)
):
    if current_account.role not in ["user", "admin"]:
        raise HTTPException(status_code=403, detail="Forbidden")

    if not pwd_context.verify(current_password, current_account.password_hash):
        return {"error": "Current password is incorrect"}

    if new_password != confirm_password:
        return {"error": "Passwords do not match"}

    current_account.password_hash = pwd_context.hash(new_password)
    db.add(current_account)
    db.commit()
    db.refresh(current_account)

    return RedirectResponse(url="/login", status_code=303)



# -------------------
# View all users (Admin only)
# -------------------
@router.get("/all_users", response_class=HTMLResponse)
def all_users(request: Request, current_account: User = Depends(get_current_account)):
    # Only admin can access
    if current_account.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")

    with Session(engine) as session:
        users = session.exec(select(User)).all()

    return templates.TemplateResponse("all_users.html", {
        "request": request,
        "account": current_account,  # admin info
        "users": users,
        "is_admin": True,            # optional flag for template
        "is_user": False
    })
    
    
####   Remove User (Admin only) ######
    
@router.get("/remove_user/{user_id}")
def remove_user(user_id: int, current_account: User = Depends(get_current_account)):
    if current_account.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")

    with Session(engine) as session:
        user_obj = session.get(User, user_id)
        if not user_obj:
            raise HTTPException(status_code=404, detail="User not found")

        try:
            # Delete related lap_data
            session.execute(text("DELETE FROM lap_data WHERE user_id = :uid"), {"uid": user_id})
            # Delete related car_data
            session.execute(text("DELETE FROM car_data WHERE user_id = :uid"), {"uid": user_id})

            # Now delete user
            session.delete(user_obj)
            session.commit()
        except Exception as e:
            session.rollback()
            raise HTTPException(status_code=500, detail=f"Error deleting user: {e}")

    return RedirectResponse(url="/all_users", status_code=303)




## Logout #####

@router.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="access_token")
    return response
