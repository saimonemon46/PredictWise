import pickle

# Load models
with open("models/laptop_model.pkl", "rb") as f:
    laptop_model = pickle.load(f)

with open("models/car_model.pkl", "rb") as f:
    car_model = pickle.load(f)

with open("models/mobile_model.pkl", "rb") as f:
    mobile_model = pickle.load(f)

def predict_price(model_type: str, features: dict):
    if model_type == "laptop":
        return laptop_model.predict([list(features.values())])[0]
    elif model_type == "car":
        return car_model.predict([list(features.values())])[0]
    elif model_type == "mobile":
        return mobile_model.predict([list(features.values())])[0]
