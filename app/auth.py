from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlmodel import Session, select
from app.database import engine
from app.models import User, Admin
from passlib.context import CryptContext
from datetime import datetime, timedelta

# ----------------- JWT & Security Settings -----------------
SECRET_KEY = "your-secret-key"  # change for production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 12  # 12 hours
COOKIE_NAME = "access_token"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# ----------------- Password Hashing -----------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Hash a plain password."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed one."""
    return pwd_context.verify(plain_password, hashed_password)

# ----------------- JWT Token -----------------
def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# # ----------------- Get Current User -----------------
# def get_current_user(request: Request):
#     token = request.cookies.get(COOKIE_NAME)
#     if not token:
#         raise HTTPException(status_code=401, detail="Not authenticated")
#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         email: str = payload.get("sub")
#         if email is None:
#             raise HTTPException(status_code=401, detail="Not authenticated")
#     except JWTError:
#         raise HTTPException(status_code=401, detail="Not authenticated")

#     with Session(engine) as session:
#         user = session.exec(select(User).where(User.email == email)).first()
#         if user is None:
#             raise HTTPException(status_code=401, detail="Not authenticated")
#         return user
    
    
# # ----------------- Get Current Admin -----------------
# def get_current_admin(token: str = Depends(oauth2_scheme)) -> Admin:
#     credentials_exception = HTTPException(
#         status_code=401,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )
#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         email: str = payload.get("sub")
#         role: str = payload.get("role")
#         if email is None or role != "admin":
#             raise credentials_exception
#     except JWTError:
#         raise credentials_exception

#     with Session(engine) as session:
#         admin = session.exec(select(Admin).where(Admin.email == email)).first()
#         if not admin:
#             raise credentials_exception
#         return admin


from fastapi import Request

def get_current_account(request: Request):
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role")
        if email is None or role is None:
            raise HTTPException(status_code=401, detail="Not authenticated")
    except JWTError:
        raise HTTPException(status_code=401, detail="Not authenticated")

    with Session(engine) as session:
        if role == "admin":
            account = session.exec(select(Admin).where(Admin.email == email)).first()
        else:
            account = session.exec(select(User).where(User.email == email)).first()

        if not account:
            raise HTTPException(status_code=401, detail="Not authenticated")

        account.role = role
        return account
