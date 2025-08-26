from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.auth import get_current_user
from app.models import User

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/user_dashboard", response_class=HTMLResponse)
def user_dashboard(request: Request, current_user: User = Depends(get_current_user)):
    # Pass the logged-in user as 'user' to the template
    return templates.TemplateResponse("user_dashboard.html", {
        "request": request,
        "user": current_user
    })
