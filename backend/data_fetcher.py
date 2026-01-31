from satellite_data import SatelliteDataFetcher
from weather_data import WeatherDataFetcher
from backend.utils import save_prediction_dataset
from datetime import datetime, timedelta
import requests

class FireDataService:
    def __init__(self):
        self.sat_fetcher = SatelliteDataFetcher()
        self.weather_fetcher = WeatherDataFetcher()

    def get_location_name(self, lat, lon):
        """Reverse geocoding using Nominatim (OSM)"""
        try:
            url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
            headers = {"User-Agent": "FirePredictAI/1.0"}
            response = requests.get(url, headers=headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                address = data.get('address', {})
                # Try to get the most specific relevant name
                town = address.get('suburb') or address.get('town') or address.get('village') or address.get('city') or address.get('county') or address.get('state_district')
                country = address.get('country', '')
                if town:
                    return f"{town}, {country}"
                return address.get('state') or country or f"Coord: {lat}, {lon}"
            return f"Coord: {lat}, {lon}"
        except:
            return f"Coord: {lat}, {lon}"

    def get_full_dataset(self, lat, lon, days=14):
        """
        Coordinates fetching from all sources, merges data, and saves CSV.
        """
        # 1. Fetch Weather Data (Daily Max for historical, hourly for display)
        weather_data = self.weather_fetcher.get_structured_data(lat, lon, days=days)
        
        # USE DAILY MAX for the LST reference to ensure we predict PEAK daily risk
        daily_max_temp = weather_data['temp_history'][-1]
        
        # 2. Fetch Satellite Data with Daily Max Ref
        sat_data = self.sat_fetcher.get_structured_data(lat, lon, days=days, air_temp_ref=daily_max_temp)
        
        # 3. Merge and prepare for CSV
        dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days-1, -1, -1)]
        
        payload = {
            "Date": dates,
            "LST_Celsius": sat_data['LST_history'],
            "NDVI": sat_data['NDVI_history'],
            "Thermal_Celsius": sat_data['Thermal_history'],
            "Air_Temperature": weather_data['temp_history'], # Peak temps
            "Humidity": weather_data['hum_history'],
            "Wind_Speed": weather_data['wind_history'],
            "Rainfall": weather_data['rain_history']
        }
        
        # 4. Save CSV
        csv_path = save_prediction_dataset(lat, lon, payload)
        
        return {
            "raw_data": payload,
            "csv_path": csv_path,
            "lat": lat,
            "lon": lon,
            "latest": {
                "LST": sat_data['LST'], # Peak LST from MODIS
                "NDVI": sat_data['NDVI'],
                "Temp": weather_data['temperature'], # "Now" for UI
                "Peak_Temp": daily_max_temp,         # "Daily Max" for Calculation
                "Humidity": weather_data['humidity'],
                "Wind": weather_data['wind'],
                "Rain": weather_data['rain']
            }
        }
