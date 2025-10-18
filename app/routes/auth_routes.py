from fastapi import APIRouter, Request, Form, Response, Depends, HTTPException, Cookie
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select
from jose import jwt, JWTError
from app.database import engine
from app.models import User, Admin
from app.auth import get_password_hash, verify_password, create_access_token
from app.database import SessionLocal

from app.routes.csvqa import get_recommendations
from app.routes.utils import save_conversation_json, load_conversations

router = APIRouter()
templates = Jinja2Templates(directory="templates")
COOKIE_NAME = "access_token"

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# ------------------- Signup -------------------
@router.get("/signup", response_class=HTMLResponse)
def get_signup(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@router.post("/signup")
def signup(name: str = Form(...), email: str = Form(...), password: str = Form(...)):
    with Session(engine) as session:
        if session.exec(select(User).where(User.email == email)).first():
            return {"error": "Email already registered"}
        user = User(name=name, email=email, password_hash=get_password_hash(password), role="user")
        session.add(user)
        session.commit()
    return RedirectResponse("/login", status_code=303)

# ------------------- Login -------------------
@router.get("/login", response_class=HTMLResponse)
def get_login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
def login(
    response: Response,
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...)  # "user" or "admin"
):
    with Session(engine) as session:
        if role == "admin":
            account = session.exec(select(Admin).where(Admin.email == email)).first()
            dashboard = "/dashboard"
        else:
            account = session.exec(select(User).where(User.email == email)).first()
            dashboard = "/dashboard"

        if not account or not verify_password(password, account.password_hash):
            return {"error": "Wrong email or password"}

        token = create_access_token({"sub": account.email, "role": role})
        resp = RedirectResponse(dashboard, status_code=303)
        resp.set_cookie(COOKIE_NAME, token, httponly=True, samesite="lax")
        return resp

# ------------------- Get current user -------------------
def get_current_user(access_token: str = Cookie(None)):
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")
        # Fetch full user from database
        db = SessionLocal()
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ------------------- Chat Page -------------------
@router.get("/chat", response_class=HTMLResponse)
def chat_page(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})

# ------------------- Ask Question -------------------
from pydantic import BaseModel
class QuestionRequest(BaseModel):
    question: str

@router.post("/chat/ask")
def ask_csvqa(request: QuestionRequest, username: str = Depends(get_current_user)):
    try:
        recommendations, context = get_recommendations(request.question)
        save_conversation_json(username, request.question, context, recommendations)
        return {"question": request.question, "recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ------------------- Chat History -------------------
@router.get("/chat/history")
def get_history(username: str = Depends(get_current_user)):
    return load_conversations(username)

# ------------------- Logout -------------------
@router.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key=COOKIE_NAME)
    return response
