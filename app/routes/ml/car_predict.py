# Routes/car_predict.py
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.utils.ml_model import predict_car_price, carData
from app.auth import get_current_account
from app.models import User
import pandas as pd
from app.database import engine
from sqlalchemy import text

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/car_form", response_class=HTMLResponse)
def car_form(
    request: Request,
    current_user: User = Depends(get_current_account)
    ):
    """Render car prediction form with dropdowns and ranges."""
    
    
    is_user = current_user.role == "user"
    is_admin = current_user.role == "admin"
    
    return templates.TemplateResponse("car_form.html", {
        "request": request,
        "is_user": is_user,
        "is_admin": is_admin,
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
    current_account: User = Depends(get_current_account)
):
    """Predict car price and save the record to DB."""

    # Only allow users to save predictions; admins can view all but not save
    if current_account.role != "user":
        return {"error": "Only users can make predictions"}

    # Prepare input for ML model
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

    # ML prediction
    predicted_price = predict_car_price(input_df)

    # Save to database
    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO car_data 
            (user_id, year, km_driven, fuel, seller_type, transmission, owner, seats,
             torque_rpm, mil_kmpl, engine_cc, max_power_num, predicted_price)
            VALUES 
            (:user_id, :year, :km_driven, :fuel, :seller_type, :transmission, :owner, :seats,
             :torque_rpm, :mil_kmpl, :engine_cc, :max_power_num, :predicted_price)
        """), {
            "user_id": current_account.id,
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

    # Render form again with prediction result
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
        "is_user": current_account.role == "user",
        "is_admin": current_account.role == "admin",
        "saved": True
    })
