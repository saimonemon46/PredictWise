# routes/chat_routes.py
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fastapi.templating import Jinja2Templates

from app.models import User
from app.auth import get_current_account
from app.routes.csvqa import get_recommendations
from app.routes.utils import save_conversation_json, load_conversations

router = APIRouter()
templates = Jinja2Templates(directory="templates")  # your templates folder

class QuestionRequest(BaseModel):
    question: str


# Chat UI page
@router.get("/chat", response_class=HTMLResponse)
def chat_page(request: Request, current_user: User = Depends(get_current_account)):
    is_user = current_user.role == "user"
    is_admin = current_user.role == "admin"

    return templates.TemplateResponse(
        "chat.html",
        {
            "request": request,
            "current_user": current_user,
            "is_user": is_user,
            "is_admin": is_admin
        }
    )



# Ask question to LLaMA
@router.post("/ask")
def ask_csvqa(request: QuestionRequest, current_user: User = Depends(get_current_account)):
    try:
        recommendations, context = get_recommendations(request.question)
        save_conversation_json(current_user.name, request.question, context, recommendations)
        return {"question": request.question, "recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Get user history
@router.get("/chat_history")
def get_history(current_user: User = Depends(get_current_account)):
    return load_conversations(current_user.name)
