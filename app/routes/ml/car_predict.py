from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.utils.ml_model import predict_car_price, carData  # your ML model & car_data.pkl
from app.auth import get_current_user
from app.models import User
import numpy as np
import pandas as pd
from app.database import engine
from sqlalchemy import text

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/car_form", response_class=HTMLResponse)
def car_form(request: Request):
    """Render car prediction form with dropdowns and ranges."""
    return templates.TemplateResponse("car_form.html", {
        "request": request,
        "fuels": carData['fuel'].unique(),
        "seller_types": carData['seller_type'].unique(),
        "transmissions": carData['transmission'].unique(),
        "owners": carData['owner'].unique(),
        "years": list(range(2000, 2026)),
        "km_range": list(range(50000, 200001, 5000)),
        "seats_range": list(range(2, 11)),
        "torque_range": list(range(1500, 6001, 100)),
        "mil_range": [round(x * 0.1, 1) for x in range(150, 401)],  # 15.0 to 40.0
        "engine_range": list(range(1000, 3001, 50)),
        "power_range": list(range(70, 301, 5))
    })

@router.post("/car_predict", response_class=HTMLResponse)
def car_predict(
    request: Request,
    year: int = Form(...),
    km_driven: int = Form(...),
    fuel: str = Form(...),
    seller_type: str = Form(...),
    transmission: str = Form(...),
    owner: str = Form(...),
    seats: float = Form(...),
    torque_rpm: int = Form(...),
    mil_kmpl: float = Form(...),
    engine_cc: float = Form(...),
    max_power_num: float = Form(...),
    current_user: User = Depends(get_current_user)
):
    # Prepare input for ML model as a DataFrame
    input_df = pd.DataFrame([{
    "year": year,
    "km_driven": km_driven,
    "fuel": fuel,
    "seller_type": seller_type,
    "transmission": transmission,
    "owner": owner,
    "seats": seats,
    "torque_rpm": torque_rpm,
    "mil_kmpl": mil_kmpl,
    "engine_cc": engine_cc,
    "max_power_num": max_power_num
}])

    # Then call your prediction function
    predicted_price = predict_car_price(input_df)

    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO car_data 
            (user_id, year, km_driven, fuel, seller_type, transmission, owner, seats,
            torque_rpm, mil_kmpl, engine_cc, max_power_num, predicted_price)
            VALUES 
            (:user_id, :year, :km_driven, :fuel, :seller_type, :transmission, :owner, :seats,
            :torque_rpm, :mil_kmpl, :engine_cc, :max_power_num, :predicted_price)
        """), {
            "user_id": current_user.id,
            "year": year,
            "km_driven": km_driven,
            "fuel": fuel,
            "seller_type": seller_type,
            "transmission": transmission,
            "owner": owner,
            "seats": seats,
            "torque_rpm": torque_rpm,
            "mil_kmpl": mil_kmpl,
            "engine_cc": engine_cc,
            "max_power_num": max_power_num,
            "predicted_price": predicted_price
        })


    return templates.TemplateResponse("car_form.html", {
        "request": request,
        "fuels": carData['fuel'].unique(),
        "seller_types": carData['seller_type'].unique(),
        "transmissions": carData['transmission'].unique(),
        "owners": carData['owner'].unique(),
        "years": list(range(2000, 2026)),
        "km_range": list(range(50000, 200001, 5000)),
        "seats_range": list(range(2, 11)),
        "torque_range": list(range(1500, 6001, 100)),
        "mil_range": [round(x * 0.1, 1) for x in range(150, 401)],
        "engine_range": list(range(1000, 3001, 50)),
        "power_range": list(range(70, 301, 5)),
        "prediction": predicted_price,
        "saved": True  # optional, can show a success message
    })
