import sys
sys.path.append(r'd:\pro1')
from diffusion_model import TemporalDiffusionModel, get_risk_level

def run_test(name, lst, ndvi, hum, wind, rain):
    print(f"\n--- Scenario: {name} ---")
    print(f"LST: {lst}C, NDVI: {ndvi}, Hum: {hum}%, Wind: {wind}km/h, Rain: {rain}mm")
    
    # Create 14 days of same data (simplified for heuristic check)
    input_series = [[lst, ndvi, hum, wind, rain]] * 14
    
    model = TemporalDiffusionModel()
    prob = model.predict_risk(input_series)
    risk = get_risk_level(prob)
    
    print(f"Fire Probability: {prob*100:.2f}%")
    print(f"Risk Level: {risk}")

if __name__ == "__main__":
    # Test cases representing different environments
    scenarios = [
        ("Desert (High Temp, Low Fuel)", 45.0, 0.04, 15, 20, 0),
        ("City (Urban Heat Island)", 38.0, 0.12, 40, 10, 0),
        ("Dry Forest (High Risk)", 35.0, 0.25, 20, 15, 0),
        ("Healthy Forest (Low Risk)", 28.0, 0.75, 60, 5, 2),
        ("Himalayan Cool (User Scenario)", 19.3, 0.50, 45, 10, 0),
        ("Thar Desert (User Coords)", 28.0, 0.03, 15, 15, 0),
        ("Cold Mountain (Thermal Gating)", 2.0, 0.30, 30, 25, 5),
        ("Freezing Tundra", -5.0, 0.05, 80, 40, 10)
    ]
    
    for s in scenarios:
        run_test(*s)
