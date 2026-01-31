import os
import pandas as pd
from datetime import datetime

def save_prediction_dataset(lat, lon, data_payload):
    """
    Saves the fetched 14-day time series data to a CSV file as proof of real data.
    Columns: Date, LST_Celsius, NDVI, Thermal_Celsius, Air_Temperature, Humidity, Wind_Speed, Rainfall
    """
    dataset_dir = 'backend/datasets'
    os.makedirs(dataset_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y-%m-%d')
    filename = f"fire_data_{lat}_{lon}_{timestamp}.csv"
    filepath = os.path.join(dataset_dir, filename)
    
    # Prepare data for DataFrame
    # payload: {Dates, LST, NDVI, Thermal, Temp, Hum, Wind, Rain} - all lists of len 14
    df = pd.DataFrame(data_payload)
    
    df.to_csv(filepath, index=False)
    print(f"Dataset saved for proof: {filepath}")
    return filepath
