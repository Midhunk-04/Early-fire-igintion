from satellite_data import SatelliteDataFetcher
from weather_data import WeatherDataFetcher
from diffusion_model import TemporalDiffusionModel, get_risk_level
from heuristics import apply_scientific_heuristics
import json
from datetime import datetime, timedelta

def test_location(name, lat, lon):
    print(f"\n{'='*20} Testing: {name} {'='*20}")
    print(f"Coordinates: {lat}, {lon}")
    
    # Validate coordinate ranges
    if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        print("ERROR: Invalid coordinates. Latitude must be -90 to 90 and Longitude -180 to 180.")
        return
    
    # 1. Fetch Satellite Data (Real GEE)
    sat_fetcher = SatelliteDataFetcher()
    sat_data = sat_fetcher.get_structured_data(lat, lon)
    
    # 2. Fetch Weather Data (Real Meteostat/OWM)
    weather_fetcher = WeatherDataFetcher()
    weather_data = weather_fetcher.get_structured_data(lat, lon)
    
    # 3. Process with Diffusion Model
    model = TemporalDiffusionModel()
    
    # Prepare sequence
    lst_hist = sat_data.get('LST_history', [20.0]*14)
    weather_hist = weather_data.get('history', [])
    
    features = []
    for i in range(14):
        temp = lst_hist[i] if i < len(lst_hist) else 20.0
        ndvi = sat_data.get('NDVI_val', 0.5)
        h = weather_hist[i]['humidity'] if i < len(weather_hist) else 50.0
        w = weather_hist[i]['wind'] if i < len(weather_hist) else 2.0
        r = weather_hist[i]['rain'] if i < len(weather_hist) else 0.0
        features.append([temp, ndvi, h, w, r])
        
    prob = model.predict_risk(features)
    risk_unadjusted = get_risk_level(prob)
    
    # 4. Apply Heuristics
    lst_val = float(sat_data.get('LST', 20))
    ndvi_val = sat_data.get('NDVI_val', 0.5)
    hum_val = weather_data.get('humidity', 50)
    wind_val = weather_data.get('wind', 2)
    
    final_risk, warnings = apply_scientific_heuristics(
        risk_unadjusted, lst_val, ndvi_val, hum_val, wind_val
    )
    
    print(f"LST: {lst_val}°C")
    print(f"NDVI: {ndvi_val}")
    print(f"Humidity: {hum_val}%")
    print(f"Wind Speed: {wind_val} m/s")
    print(f"Model Probability: {prob*100:.2f}%")
    print(f"Initial Risk: {risk_unadjusted}")
    print(f"Final Adjusted Risk: {final_risk}")
    if warnings:
        print(f"Alerts: {', '.join(warnings)}")
    return final_risk

if __name__ == "__main__":
    locations = [
        ("User Requested Area", 33.544555, 75.647787),
        # ("Cold (Yakutsk, Russia)", 62.0397, 129.7426),
        # ("Moderate (London, UK)", 51.5074, -0.1278),
    ]
    
    for name, lat, lon in locations:
        try:
            test_location(name, lat, lon)
        except Exception as e:
            print(f"Error testing {name}: {e}")
