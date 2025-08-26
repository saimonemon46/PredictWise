import pickle
import os
import numpy as np

# Base path to models folder (relative to ml_model.py)
BASE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "models")

# Laptop data and model
with open(os.path.join(BASE_DIR, "Lap_data.pkl"), "rb") as f:
    lapData = pickle.load(f)

with open(os.path.join(BASE_DIR, "Lap_model.pkl"), "rb") as f:
    lapPipe = pickle.load(f)

def predict_lap_price(data):
    return int(np.exp(lapPipe.predict(data)[0]))

# Car data and model
with open(os.path.join(BASE_DIR, "car_data.pkl"), "rb") as f:
    carData = pickle.load(f)

with open(os.path.join(BASE_DIR, "car_model.pkl"), "rb") as f:
    carPipe = pickle.load(f)

def predict_car_price(data):
    return int(np.exp(carPipe.predict(data)[0]))
