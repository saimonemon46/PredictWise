from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from app.database import engine
from app.auth import get_current_user
from app.models import User
from app.utils.ml_model import lapData, predict_lap_price
import pandas as pd
import numpy as np

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/laptop_form", response_class=HTMLResponse)
def laptop_form(request: Request):
    """Render laptop prediction form with dropdowns."""
    return templates.TemplateResponse("laptop_form.html", {
        "request": request,
        "companies": lapData['Company'].unique(),
        "types": lapData['TypeName'].unique(),
        "cpus": lapData['Cpu brand'].unique(),
        "gpus": lapData['Gpu brand'].unique(),
        "oss": lapData['os'].unique(),
        # Add numeric ranges if you want dropdowns for RAM, weight, screen_size, etc.
        "ram_range": list(range(2, 65, 2)),           # Example: 2GB to 64GB
        "weight_range": [round(x * 0.1, 1) for x in range(20, 101)],  # 2.0kg to 10.0kg
        "screen_size_range": [round(x * 0.1, 1) for x in range(120, 181)],  # 12.0" to 18.0"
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
    current_user: User = Depends(get_current_user)
):
    # Convert yes/no to 1/0
    touchscreen_bool = touchscreen.strip().lower() == 'yes'
    ips_bool = ips.strip().lower() == 'yes'


    # Calculate PPI
    x_res, y_res = map(int, resolution.split("x"))
    ppi = ((x_res**2 + y_res**2)**0.5) / screen_size

    # Prepare DataFrame for ML model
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

    # Predict price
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
            "touchscreen": touchscreen_bool,  # boolean
            "ips": ips_bool,                 # boolean
            "screen_size": screen_size,
            "resolution": resolution,
            "cpu": cpu,
            "hdd": hdd,
            "ssd": ssd,
            "gpu": gpu,
            "os": os,
            "predicted_price": predicted_price
        })


    return templates.TemplateResponse("laptop_form.html", {
        "request": request,
        "companies": lapData['Company'].unique(),
        "types": lapData['TypeName'].unique(),
        "cpus": lapData['Cpu brand'].unique(),
        "gpus": lapData['Gpu brand'].unique(),
        "oss": lapData['os'].unique(),
        "prediction": predicted_price,
        "saved": True
    })
