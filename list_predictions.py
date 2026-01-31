from app import app
from models import db, Prediction

with app.app_context():
    predictions = Prediction.query.order_by(Prediction.id.desc()).limit(10).all()
    for p in predictions:
        print(f"ID: {p.id}, Lat: {p.latitude}, Lon: {p.longitude}, Temp: {p.avg_temperature}, NDVI: {p.ndvi_value}, Risk: {p.risk_level}, Region: {p.region_name}")
