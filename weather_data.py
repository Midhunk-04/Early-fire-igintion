import requests
import json
import random
from datetime import datetime, timedelta

class WeatherDataFetcher:
    """
    Scientific Weather Fetcher using Open-Meteo.
    Fetches 14 days of historical data and forecast.
    """
    def __init__(self):
        self.api_url = "https://api.open-meteo.com/v1/forecast"

    def get_structured_data(self, lat, lon, days=14):
        """Fetch 14-day weather time-series"""
        params = {
            "latitude": float(lat),
            "longitude": float(lon),
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
            "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
            "past_days": days,
            "timezone": "auto" # Use local timezone for easier interpretation
        }
        
        try:
            response = requests.get(self.api_url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                current = data.get('current', {})
                hourly = data.get('hourly', {})
                
                # 1. Real-Time "Now" Values
                temp_now = current.get('temperature_2m', 25.0)
                hum_now = current.get('relative_humidity_2m', 50.0)
                wind_now = current.get('wind_speed_10m', 2.0) / 3.6 # km/h to m/s
                rain_now = current.get('precipitation', 0.0)

                # 2. Historical Daily Aggregates (Daily Max for Temp/Wind, Total for Rain)
                daily_temp = []
                daily_hum = []
                daily_wind = []
                daily_rain = []
                
                total_hours = days * 24
                for i in range(0, total_hours, 24):
                    chunk_t = hourly.get('temperature_2m', [])[i:i+24]
                    chunk_h = hourly.get('relative_humidity_2m', [])[i:i+24]
                    chunk_w = hourly.get('wind_speed_10m', [])[i:i+24]
                    chunk_r = hourly.get('precipitation', [])[i:i+24]
                    
                    if chunk_t:
                        # Use MAX for Temp and Wind as they drive risk peaks
                        daily_temp.append(max(chunk_t))
                        daily_hum.append(sum(chunk_h)/len(chunk_h))
                        daily_wind.append(max(chunk_w) / 3.6) 
                        daily_rain.append(sum(chunk_r))
                
                return {
                    "temp_history": daily_temp[-days:],
                    "hum_history": daily_hum[-days:],
                    "wind_history": daily_wind[-days:],
                    "rain_history": daily_rain[-days:],
                    "temperature": temp_now,
                    "humidity": hum_now,
                    "wind": wind_now,
                    "rain": rain_now,
                    "source": "Open-Meteo Real-Time (Hourly)"
                }
            else:
                return self.get_scientific_defaults(days)
        except Exception as e:
            print(f"Weather Fetch Error: {e}")
            return self.get_scientific_defaults(days)

    def get_scientific_defaults(self, days=14):
        return {
            "temp_history": [22.0 + random.uniform(-3, 3) for _ in range(days)],
            "hum_history": [50.0 + random.uniform(-10, 10) for _ in range(days)],
            "wind_history": [2.0 + random.uniform(-1, 3) for _ in range(days)],
            "rain_history": [0.0 + (5.0 if random.random() > 0.8 else 0) for _ in range(days)],
            "humidity": 50.0,
            "wind": 2.0,
            "rain": 0.0,
            "source": "Scientific Fallback (Weather API Unavailable)"
        }
