from backend.data_fetcher import FireDataService

def test_geocoding():
    service = FireDataService()
    test_coords = [
        (10.9546, 76.6807, "Perur"),
        (-37.5, -72.6, "Chile"),
        (-36.7, 146.4, "Victoria")
    ]
    
    print("--- TESTING REVERSE GEOCODING ---")
    for lat, lon, expected in test_coords:
        name = service.get_location_name(lat, lon)
        print(f"Coords: ({lat}, {lon}) -> Result: {name}")

if __name__ == "__main__":
    test_geocoding()
