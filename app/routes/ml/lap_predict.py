# Routes/laptop_predict.py
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from app.database import engine
from app.auth import get_current_account
from app.models import User
from app.utils.ml_model import lapData, predict_lap_price
import pandas as pd

router = APIRouter()
templates = Jinja2Templates(directory="templates")

    

@router.get("/laptop_form", response_class=HTMLResponse)
def laptop_form(
    request: Request,
    current_user: User = Depends(get_current_account)  # <- must be inside parameters
):
    """Render laptop prediction form with dropdowns and numeric ranges."""
    
    is_user = current_user.role == "user"
    is_admin = current_user.role == "admin"

    return templates.TemplateResponse("laptop_form.html", {
        "request": request,
        "current_user": current_user,   # pass full user if needed
        "is_user": is_user,
        "is_admin": is_admin,
        "companies": lapData['Company'].unique(),
        "types": lapData['TypeName'].unique(),
        "cpus": lapData['Cpu brand'].unique(),
        "gpus": lapData['Gpu brand'].unique(),
        "oss": lapData['os'].unique(),
        "ram_range": list(range(2, 65, 2)),  # 2GB to 64GB
        "weight_range": [round(x * 0.1, 1) for x in range(20, 101)],
        "screen_size_range": [round(x * 0.1, 1) for x in range(120, 181)],
    })

@router.post("/laptop_predict", response_class=HTMLResponse)
def laptop_predict(
    request: Request,
    company: str = Form(...),
    type: str = Form(...),
    ram: int = Form(...),
    weight: float = Form(...),
    touchscreen: str = Form(...),
    ips: str = Form(...),
    screen_size: float = Form(...),
    resolution: str = Form(...),
    cpu: str = Form(...),
    hdd: int = Form(...),
    ssd: int = Form(...),
    gpu: str = Form(...),
    os: str = Form(...),
    current_user: User = Depends(get_current_account)
):
    """Predict laptop price and save to database."""
    
    if current_user.role != "user":
        return {"error": "Only users can make predictions"}

    touchscreen_bool = touchscreen.strip().lower() == "yes"
    ips_bool = ips.strip().lower() == "yes"

    try:
        x_res, y_res = map(int, resolution.lower().split("x"))
        ppi = ((x_res ** 2 + y_res ** 2) ** 0.5) / screen_size
    except Exception:
        ppi = 0

    input_df = pd.DataFrame([{
        "Company": company,
        "TypeName": type,
        "Ram": ram,
        "Weight": weight,
        "Touchscreen": touchscreen_bool,
        "Ips": ips_bool,
        "ppi": ppi,
        "Cpu brand": cpu,
        "HDD": hdd,
        "SSD": ssd,
        "Gpu brand": gpu,
        "os": os
    }])

    predicted_price = predict_lap_price(input_df)

    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO lap_data 
            (user_id, company, "type", ram, weight, touchscreen, ips, screen_size, resolution, cpu, hdd, ssd, gpu, os, predicted_price)
            VALUES 
            (:user_id, :company, :type, :ram, :weight, :touchscreen, :ips, :screen_size, :resolution, :cpu, :hdd, :ssd, :gpu, :os, :predicted_price)
        """), {
            "user_id": current_user.id,
            "company": company,
            "type": type,
            "ram": ram,
            "weight": weight,
            "touchscreen": touchscreen_bool,
            "ips": ips_bool,
            "screen_size": screen_size,
            "resolution": resolution,
            "cpu": cpu,
            "hdd": hdd,
            "ssd": ssd,
            "gpu": gpu,
            "os": os,
            "predicted_price": predicted_price
        })

    # Pass user info to template too
    return templates.TemplateResponse("laptop_form.html", {
        "request": request,
        "current_user": current_user,
        "is_user": current_user.role == "user",
        "is_admin": current_user.role == "admin",
        "companies": lapData['Company'].unique(),
        "types": lapData['TypeName'].unique(),
        "cpus": lapData['Cpu brand'].unique(),
        "gpus": lapData['Gpu brand'].unique(),
        "oss": lapData['os'].unique(),
        "ram_range": list(range(2, 65, 2)),
        "weight_range": [round(x * 0.1, 1) for x in range(20, 101)],
        "screen_size_range": [round(x * 0.1, 1) for x in range(120, 181)],
        "prediction": predicted_price,
        "saved": True
    })
