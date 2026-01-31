import os
import sys

# Ensure d:\pro1 is in sys.path
sys.path.append(r'd:\pro1')

from backend.data_fetcher import FireDataService
from diffusion_model import TemporalDiffusionModel, get_risk_level
import ee

def test_specific_coords(lat, lon):
    print(f"Testing Coordinates: {lat}, {lon}")
    try:
        ee.Initialize()
        
        service = FireDataService()
        print("Fetching data (this may take 10-20 seconds)...")
        data_bundle = service.get_full_dataset(lat, lon, days=14)
        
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

        print("\n=== TEST RESULTS ===")
        print(f"Location: {lat}, {lon}")
        print(f"Fire Probability: {prob*100:.2f}%")
        print(f"Risk Level: {risk}")
        print(f"Current Temp: {latest_vals['Temp']:.2f} C")
        print(f"Current NDVI: {latest_vals['NDVI']:.3f}")
        print(f"CSV Proof Saved to: {data_bundle['csv_path']}")
        print("====================\n")

    except Exception as e:
        print(f"Test Failed: {e}")

if __name__ == "__main__":
    test_specific_coords(30.94966657542085, 79.33293555668484)
