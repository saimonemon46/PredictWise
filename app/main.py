from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.routes import auth_routes, user, admin
from app.routes.ml import laptop, car, mobile

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(auth_routes.router)
app.include_router(user.router)
app.include_router(admin.router)
app.include_router(laptop.router)
app.include_router(car.router)
app.include_router(mobile.router)
