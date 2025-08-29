# Routes/car_history.py
from fastapi import APIRouter, Request, Query, Depends
from fastapi.responses import StreamingResponse, HTMLResponse
from sqlalchemy import text
from app.database import engine
import pandas as pd
import io
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from app.utils.ml_model import carData  # for dropdown options
from fastapi.templating import Jinja2Templates
from app.auth import get_current_account
from app.models import User

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Allowed columns for sorting to prevent SQL injection
ALLOWED_SORT_COLUMNS = {"year", "fuel", "transmission", "predicted_price", "seller_type"}


# ---------- Common data fetch ----------

def fetch_car_data(
    current_account: User,
    transmission: str | None,
    fuel: str | None,
    seller_type: str | None,
    sort_by: str | None,
    sort_dir: str | None
):
    # If admin, user_id = None (no filter); else filter by current user
    user_id = None if current_account.role == "admin" else current_account.id

    query = "SELECT * FROM car_data WHERE 1=1"
    params = {}

    if user_id is not None:
        query += " AND user_id = :user_id"
        params["user_id"] = user_id

    if transmission:
        query += " AND transmission = :transmission"
        params["transmission"] = transmission

    if fuel:
        query += " AND fuel = :fuel"
        params["fuel"] = fuel

    if seller_type:
        query += " AND seller_type = :seller_type"
        params["seller_type"] = seller_type

    if sort_by in ALLOWED_SORT_COLUMNS:
        direction = "DESC" if (sort_dir or "").lower() == "desc" else "ASC"
        query += f" ORDER BY {sort_by} {direction}"

    with engine.begin() as conn:
        df_db = pd.read_sql(text(query), conn, params=params)
    return df_db


# ---------- Page ----------
@router.get("/car_history", response_class=HTMLResponse)
def car_history(
    request: Request,
    current_account: User = Depends(get_current_account),
    transmission: str | None = Query(None),
    fuel: str | None = Query(None),
    seller_type: str | None = Query(None),
    sort_by: str | None = Query(None),
    sort_dir: str | None = Query(None)
):
    # Fetch data
    df_db = fetch_car_data(current_account, transmission, fuel, seller_type, sort_by, sort_dir)
    rows = df_db.to_dict(orient="records")

    # Track role
    is_admin = current_account.role == "admin"
    is_user = current_account.role == "user"

    return templates.TemplateResponse("car_history.html", {
        "request": request,
        "rows": rows,
        "count": len(rows),
        "fuels": sorted(carData['fuel'].unique()),
        "transmissions": sorted(carData['transmission'].unique()),
        "seller_types": sorted(carData['seller_type'].unique()),
        "account": current_account,  # pass the logged-in user/admin
        "is_admin": is_admin,
        "is_user": is_user
    })



# ---------- Exports (CSV, Excel, PDF) ----------
@router.get("/car_history/export/csv")
def export_csv(
    current_account: User = Depends(get_current_account),
    transmission: str | None = None,
    fuel: str | None = None,
    seller_type: str | None = None,
    sort_by: str | None = None,
    sort_dir: str = "asc"
):
    data = fetch_car_data(current_account, transmission, fuel, seller_type, sort_by, sort_dir)
    stream = io.BytesIO()
    data.to_csv(stream, index=False)
    stream.seek(0)
    return StreamingResponse(
        stream,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=car_history.csv"}
    )

@router.get("/car_history/export/excel")
def export_excel(
    current_account: User = Depends(get_current_account),
    transmission: str | None = None,
    fuel: str | None = None,
    seller_type: str | None = None,
    sort_by: str | None = None,
    sort_dir: str = "asc"
):
    data = fetch_car_data(current_account, transmission, fuel, seller_type, sort_by, sort_dir)
    stream = io.BytesIO()
    with pd.ExcelWriter(stream, engine="openpyxl") as writer:
        data.to_excel(writer, index=False, sheet_name="History")
    stream.seek(0)
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=car_history.xlsx"}
    )

@router.get("/car_history/export/pdf")
def export_pdf(
    current_account: User = Depends(get_current_account),
    transmission: str | None = None,
    fuel: str | None = None,
    seller_type: str | None = None,
    sort_by: str | None = None,
    sort_dir: str = "asc"
):
    data = fetch_car_data(current_account, transmission, fuel, seller_type, sort_by, sort_dir)
    stream = io.BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=landscape(A4))
    table_data = [data.columns.tolist()] + data.values.tolist()
    table = Table(table_data, repeatRows=1)
    style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4CAF50")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 9),
        ('FONTSIZE', (0,1), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ])
    table.setStyle(style)
    doc.build([table])
    stream.seek(0)
    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=car_history.pdf"}
    )
