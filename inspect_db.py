from app import app
from models import db, Prediction
import json

with app.app_context():
    p = Prediction.query.get(41)
    if p:
        print(f"ID: {p.id}")
        print(f"Region: {p.region_name}")
        print(f"Latitude: {p.latitude}")
        print(f"Longitude: {p.longitude}")
        print(f"Fire Prob: {p.fire_probability}")
        print(f"Avg Temp: {p.avg_temperature}")
        print(f"NDVI: {p.ndvi_value}")
        print(f"History: {p.history_json}")
    else:
        print("Prediction 41 not found.")
