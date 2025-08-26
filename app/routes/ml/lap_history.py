# Routes/lap_history.py
from fastapi import APIRouter, Request, Query, Depends
from fastapi.responses import StreamingResponse, HTMLResponse
from sqlalchemy import text
from app.database import engine
import pandas as pd
import io
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from app.utils.ml_model import lapData  # for dropdown options
from fastapi.templating import Jinja2Templates
from app.auth import get_current_user
from app.models import User

router = APIRouter()
templates = Jinja2Templates(directory="templates")

ALLOWED_SORT_COLUMNS = {"company", "type"}

# ---------- Common data fetch ----------
def fetch_lap_data(user_id: int, company: str | None, type_: str | None, sort_by: str | None, sort_dir: str | None):
    query = "SELECT * FROM lap_data WHERE user_id = :user_id"
    params = {"user_id": user_id}
    if company:
        query += " AND company = :company"
        params["company"] = company
    if type_:
        query += " AND type = :type"
        params["type"] = type_

    if sort_by in ALLOWED_SORT_COLUMNS:
        direction = "DESC" if sort_dir == "desc" else "ASC"
        query += f" ORDER BY {sort_by} {direction}"

    with engine.begin() as conn:
        df_db = pd.read_sql(text(query), conn, params=params)
    return df_db

# ---------- Page ----------
@router.get("/lap_history", response_class=HTMLResponse)
def lap_history(
    request: Request,
    current_user: User = Depends(get_current_user),
    company: str | None = Query(None),
    type_: str | None = Query(None),
    sort_by: str | None = Query(None),
    sort_dir: str | None = Query(None)
):
    df_db = fetch_lap_data(current_user.id, company, type_, sort_by, sort_dir)
    rows = df_db.to_dict(orient="records")
    return templates.TemplateResponse("lap_history.html", {
        "request": request,
        "rows": rows,
        "count": len(rows),
        "companies": sorted(lapData['Company'].unique()),
        "types": sorted(lapData['TypeName'].unique())
    })

# ---------- CSV Export ----------
@router.get("/lap_history/export/csv")
def export_csv(
    current_user: User = Depends(get_current_user),
    company: str | None = None,
    type_: str | None = None,
    sort_by: str | None = None,
    sort_dir: str = "asc"
):
    data = fetch_lap_data(current_user.id, company, type_, sort_by, sort_dir)

    stream = io.BytesIO()
    data.to_csv(stream, index=False)
    stream.seek(0)

    return StreamingResponse(
        stream,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=lap_history.csv"}
    )

# ---------- Excel Export ----------
@router.get("/lap_history/export/excel")
def export_excel(
    current_user: User = Depends(get_current_user),
    company: str | None = None,
    type_: str | None = None,
    sort_by: str | None = None,
    sort_dir: str = "asc"
):
    data = fetch_lap_data(current_user.id, company, type_, sort_by, sort_dir)

    stream = io.BytesIO()
    with pd.ExcelWriter(stream, engine="openpyxl") as writer:
        data.to_excel(writer, index=False, sheet_name="History")
    stream.seek(0)

    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=lap_history.xlsx"}
    )

# ---------- PDF Export ----------
@router.get("/lap_history/export/pdf")
def export_pdf(
    current_user: User = Depends(get_current_user),
    company: str | None = None,
    type_: str | None = None,
    sort_by: str | None = None,
    sort_dir: str = "asc"
):
    data = fetch_lap_data(current_user.id, company, type_, sort_by, sort_dir)

    stream = io.BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=A4)

    table_data = [data.columns.tolist()] + data.values.tolist()
    table = Table(table_data)
    style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4CAF50")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ])
    table.setStyle(style)

    doc.build([table])
    stream.seek(0)

    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=lap_history.pdf"}
    )
