from fastapi import APIRouter

router = APIRouter()

@router.get("/admin_dashboard")
def dashboard():
    return {"message": "Admin dashboard"}
