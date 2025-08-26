from fastapi import APIRouter, Request, Form, Response, Depends, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select
from jose import jwt, JWTError
from app.database import engine
from app.models import User
from app.auth import get_password_hash, verify_password, create_access_token

router = APIRouter()
templates = Jinja2Templates(directory="templates")
COOKIE_NAME = "access_token"

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# -------------------
# Current user utility
# -------------------
def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == email)).first()
        if not user:
            raise credentials_exception
        return user

# -------------------
# Signup routes
# -------------------
@router.get("/signup", response_class=HTMLResponse)
def get_signup(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@router.post("/signup")
def signup(name: str = Form(...), email: str = Form(...), password: str = Form(...)):
    with Session(engine) as session:
        if session.exec(select(User).where(User.email == email)).first():
            return {"error": "Email already registered"}
        user = User(name=name, email=email, password_hash=get_password_hash(password))
        session.add(user)
        session.commit()
    return RedirectResponse("/login", status_code=303)

# -------------------
# Login routes
# -------------------
@router.get("/login", response_class=HTMLResponse)
def get_login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
def login(response: Response, email: str = Form(...), password: str = Form(...)):
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == email)).first()
        if not user or not verify_password(password, user.password_hash):
            return {"error": "Invalid credentials"}
        token = create_access_token({"sub": user.email})
        resp = RedirectResponse("/user_dashboard", status_code=303)  # <-- changed to /user_dashboard
        resp.set_cookie(COOKIE_NAME, token, httponly=True, samesite="lax")
        return resp
