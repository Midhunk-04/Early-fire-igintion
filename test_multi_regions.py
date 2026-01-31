import os
import sys
import ee

# Ensure d:\pro1 is in sys.path
sys.path.append(r'd:\pro1')

from backend.data_fetcher import FireDataService
from diffusion_model import TemporalDiffusionModel, get_risk_level

def test_region(name, lat, lon):
    print(f"\n--- TESTING REGION: {name} ({lat}, {lon}) ---")
    try:
        print(f"Fetching data for {name}...")
        service = FireDataService()
        data_bundle = service.get_full_dataset(lat, lon, days=14)
        print(f"Data fetched for {name}.")
        
        raw_data = data_bundle['raw_data']
        latest_vals = data_bundle['latest']

        input_series = []
        for i in range(14):
            input_series.append([
                float(raw_data['LST_Celsius'][i]),
                float(raw_data['NDVI'][i]),
                float(raw_data['Humidity'][i]),
                float(raw_data['Wind_Speed'][i]),
                float(raw_data['Rainfall'][i])
            ])

        model = TemporalDiffusionModel()
        prob = model.predict_risk(input_series)
        risk = get_risk_level(prob)

        print(f"Fire Probability: {prob*100:.2f}%")
        print(f"Risk Level: {risk}")
        print(f"LST: {latest_vals['LST']:.2f} C | Air Temp: {latest_vals['Temp']:.2f} C")
        print(f"NDVI: {latest_vals['NDVI']:.3f}")
        print(f"Humidity: {latest_vals['Humidity']}%")
        print(f"Source: {data_bundle['raw_data'].get('source', 'GEE')}")
        print("------------------------------------------")

    except Exception as e:
        print(f"Test Failed for {name}: {e}")

if __name__ == "__main__":
    try:
        ee.Initialize()
    except:
        pass
        
    regions = [
        ("Mudumalai Forest, TN", 11.59, 76.53),
        ("Chennai City, TN", 13.04, 80.28),
        ("Palakkad, KL", 10.78, 76.65),
        ("Perur, TN", 10.9546, 76.6807)
    ]
    for name, lat, lon in regions:
        test_region(name, lat, lon)
