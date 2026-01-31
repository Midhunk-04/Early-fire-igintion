def apply_scientific_heuristics(risk_level, lst, ndvi, humidity, wind_speed):
    """
    Apply scientific heuristics to adjust prediction risk levels 
    based on critical environmental thresholds:
    - LST > 35°C
    - NDVI < 0.3
    - Humidity < 25%
    - Wind Speed > 6 m/s
    """
    levels = ["Low", "Moderate", "High", "Extreme"]
    try:
        current_idx = levels.index(risk_level.capitalize())
    except ValueError:
        current_idx = 0 # Default to Low if unknown
    
    warnings = []
    
    # Check conditions
    heat_stress = lst > 35.0
    drought_stress = ndvi < 0.3
    low_humidity = humidity < 25.0
    high_wind = wind_speed > 6.0
    
    if heat_stress: warnings.append("High Land Surface Temperature (>35°C)")
    if drought_stress: warnings.append("Vegetation Drought Stress (NDVI < 0.3)")
    if low_humidity: warnings.append("Critical Low Humidity (<25%)")
    if high_wind: warnings.append("Dangerous Wind Speed (>6 m/s)")
    
    # Heuristic Logic: If any critical condition is met, elevate risk by one level
    # This acts as a safety layer over the ML model.
    if (heat_stress or drought_stress or low_humidity or high_wind) and current_idx < 3:
        current_idx += 1
        return levels[current_idx], warnings
        
    return levels[current_idx], warnings
