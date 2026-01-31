import os
import sys
import ee
import pandas as pd
from datetime import datetime

# Ensure the root directory is in sys.path
sys.path.append(os.getcwd())

from backend.data_fetcher import FireDataService
from diffusion_model import TemporalDiffusionModel, get_risk_level

def test_region(name, lat, lon):
    print(f"\n[+] TESTING REGION: {name} ({lat}, {lon})")
    try:
        print(f"    Fetching real-time data from GEE and Open-Meteo...")
        service = FireDataService()
        data_bundle = service.get_full_dataset(lat, lon, days=14)
        print(f"    Data successfully fetched and saved to {data_bundle['csv_path']}")
        
        raw_data = data_bundle['raw_data']
        latest_vals = data_bundle['latest']

        # Prepare 14-day history for the Temporal Diffusion Model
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

        print(f"    --- ANALYSIS RESULTS ---")
        print(f"    Predicted Fire Probability: {prob*100:.2f}%")
        print(f"    Risk Level: {risk}")
        print(f"    Current Metrics:")
        print(f"      - LST (Peak): {latest_vals['LST']:.2f} C")
        print(f"      - NDVI (Fuel): {latest_vals['NDVI']:.3f} {'(Dry/Risk Zone)' if 0.2 <= latest_vals['NDVI'] <= 0.45 else ''}")
        print(f"      - Humidity: {latest_vals['Humidity']}%")
        print(f"      - Wind Speed: {latest_vals['Wind']} km/h")
        print(f"      - Rainfall: {latest_vals['Rain']} mm")
        print(f"    -------------------------")

        return {
            "Region": name,
            "Lat": lat,
            "Lon": lon,
            "Probability": f"{prob*100:.2f}%",
            "Risk": risk,
            "LST": latest_vals['LST'],
            "NDVI": latest_vals['NDVI']
        }

    except Exception as e:
        print(f"    [!] Test Failed for {name}: {e}")
        return None

if __name__ == "__main__":
    print("Initializing Google Earth Engine...")
    try:
        ee.Initialize()
        print("GEE Initialized successfully.")
    except Exception as e:
        print(f"GEE Initialization failed: {e}")
        print("Attempting to authenticate...")
        # In a real environment, we might need to run authenticate_gee.py
        # But for now, let's assume it's working or try to proceed.
        
    regions = [
        ("Bandipur National Park, KA (High Risk Zone)", 11.666, 76.626),
        ("Silent Valley National Park, KL (Dense forest)", 11.130, 76.429),
        ("Tirupati/Seshachalam Hills, AP (Fire Prone)", 13.628, 79.419),
        ("Agumbe, KA (High Rainfall/Low Risk)", 13.510, 75.093),
        ("Kochi, KL (Coastal/Urban - Low Risk)", 9.931, 76.267),
        ("Vijayawada, AP (Hot Inland - Moderate/High)", 16.506, 80.648),
        ("Ooty/Nilgiris, TN (High Altitude - Variable)", 11.410, 76.703),
        ("Coimbatore South, TN (User Reported)", 10.95, 76.96)
    ]
    
    results = []
    for name, lat, lon in regions:
        res = test_region(name, lat, lon)
        if res:
            results.append(res)
    
    if results:
        print("\n=== SUMMARY OF FIRE RISK ANALYSIS IN SOUTH INDIA ===")
        df = pd.DataFrame(results)
        print(df.to_string(index=False))
        print("=====================================================")
    else:
        print("\nNo results to display due to errors.")
