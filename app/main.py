from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import init_db
from app.routes import auth_routes, dashboard
from app.routes.ml import lap_predict, lap_history, car_predict, car_history
from app.routes import csv_routes  # LLaMA API router

# ---------------------------
# Main App
# ---------------------------
app = FastAPI(title="PredictWise App")

@app.on_event("startup")
def on_startup():
    init_db()

# Static & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# ---------------------------
# Routers
# ---------------------------
app.include_router(auth_routes.router)
app.include_router(dashboard.router)

app.include_router(lap_predict.router)
app.include_router(lap_history.router)
app.include_router(car_predict.router)
app.include_router(car_history.router)

app.include_router(csv_routes.router)