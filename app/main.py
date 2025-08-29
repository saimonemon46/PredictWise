from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.routes import auth_routes
from app.routes.ml import lap_predict, lap_history, car_predict, car_history
from app.database import init_db
from app.routes import dashboard




app = FastAPI(title="PredictWise App")

@app.on_event("startup")
def on_startup():
    init_db()  # creates tables automatically if they don't exist

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


from fastapi import Request

# @app.get("/")
# def home(request: Request):
#     return {"message": "Welcome to PredictWise!"}



@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})





app.include_router(auth_routes.router)
app.include_router(dashboard.router) # contains both user and admin endpoints


app.include_router(lap_predict.router)
app.include_router(lap_history.router)

app.include_router(car_predict.router)
app.include_router(car_history.router)


