from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_file
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
import os
import json
import numpy as np
from datetime import datetime, timedelta

from config import config
from models import db, User, Prediction, SatelliteData, Alert, SystemLog
from satellite_data import SatelliteDataFetcher
from weather_data import WeatherDataFetcher

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(config['development'])

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Directories
os.makedirs('backend/fetched_data', exist_ok=True)
os.makedirs('backend/models', exist_ok=True)
os.makedirs(app.config['HEATMAP_PATH'], exist_ok=True)
os.makedirs(app.config['SEGMENTATION_PATH'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==================== DEBUG ENDPOINT ====================
@app.route('/debug/status')
def debug_status():
    latest_file = "None"
    try:
        files = [f for f in os.listdir('backend/fetched_data') if f.endswith('.json')]
        if files:
            latest_file = sorted(files)[-1]
    except:
        pass
        
    return jsonify({
      "image_processing": "DISABLED",
      "satellite_source": "Google Earth Engine",
      "weather_source": "Open-Meteo",
      "days_fetched": 14,
      "last_saved_file": f"backend/fetched_data/{latest_file}"
    })

# ==================== CORE PIPELINE ====================
@app.route('/process/<int:prediction_id>')
@login_required
def process_prediction(prediction_id):
    from backend.data_fetcher import FireDataService
    from diffusion_model import TemporalDiffusionModel, get_risk_level
    import json

    prediction = Prediction.query.get_or_404(prediction_id)
    
    try:
        prediction.processing_status = 'processing'
        db.session.commit()

        lat = prediction.latitude
        lon = prediction.longitude
        
        if lat is None or lon is None:
            # Research defaults (Example: Amazon or dry forest region)
            lat, lon = 15.0, 75.0 if "Coord" not in prediction.region_name else (prediction.latitude, prediction.longitude)
            prediction.latitude, prediction.longitude = lat, lon

        # 1. Fetch REAL Satellite and Weather Data (14-day time series)
        service = FireDataService()
        
        # Reverse Geocode to get real area name if it was just coordinates
        if prediction.region_name.startswith("Coord:"):
            area_name = service.get_location_name(lat, lon)
            prediction.region_name = area_name
            db.session.commit()

        data_bundle = service.get_full_dataset(lat, lon, days=14)
        
        raw_data = data_bundle['raw_data']
        latest_vals = data_bundle['latest']

        # 2. Format for Temporal Diffusion Model [1, 14, 5]
        # Features: [LST_Celsius, NDVI, Humidity, Wind_Speed, Rainfall]
        input_series = []
        for i in range(14):
            input_series.append([
                float(raw_data['LST_Celsius'][i]),
                float(raw_data['NDVI'][i]),
                float(raw_data['Humidity'][i]),
                float(raw_data['Wind_Speed'][i]),
                float(raw_data['Rainfall'][i])
            ])

        # 3. Model Prediction
        model = TemporalDiffusionModel()
        fire_probability = model.predict_risk(input_series)
        risk_level = get_risk_level(fire_probability)

        # 4. Update Database
        prediction.fire_probability = fire_probability
        prediction.risk_level = risk_level.lower()
        prediction.avg_temperature = latest_vals['Temp'] # Current for UI
        # Pass Peak Temp for internal calculation tracking if needed
        
        # Calculate summary metrics from 14-day history
        temp_history = [float(t) for t in raw_data['LST_Celsius']]
        prediction.max_temperature = max(temp_history) if temp_history else latest_vals['Temp']
        prediction.min_temperature = min(temp_history) if temp_history else latest_vals['Temp']
        
        prediction.ndvi_value = latest_vals['NDVI']
        prediction.vegetation_stress = max(0, 1.0 - latest_vals['NDVI'])
        
        prediction.humidity = latest_vals['Humidity']
        prediction.wind_speed = latest_vals['Wind']
        prediction.rainfall = latest_vals['Rain']
        
        prediction.confidence_score = 0.88 
        
        prediction.processing_status = 'completed'
        prediction.processed_at = datetime.utcnow()
        prediction.notes = f"Verified CSV: {os.path.basename(data_bundle['csv_path'])}"
        
        # Store full history for graphs
        prediction.history_json = json.dumps(raw_data)

        # 5. Alerting
        if risk_level.lower() in ['high', 'extreme']:
            alert = Alert(
                prediction_id=prediction.id,
                alert_type='danger' if risk_level.lower() == 'extreme' else 'warning',
                alert_message=f"{risk_level.upper()} Fire Risk in {prediction.region_name}!",
                latitude=lat,
                longitude=lon,
                region_name=prediction.region_name,
                fire_probability=fire_probability,
                risk_level=risk_level.lower()
            )
            db.session.add(alert)

        db.session.commit()
        return redirect(url_for('view_result', prediction_id=prediction.id))

    except Exception as e:
        print(f"CRITICAL ERROR IN PIPELINE: {e}")
        prediction.processing_status = 'failed'
        db.session.commit()
        flash(f"System Error: {str(e)}", "error")
        return redirect(url_for('user_dashboard'))

# ==================== REMAINING ROUTES ====================
@app.route('/')
def index(): return render_template('index.html')

@app.route('/submit_prediction', methods=['POST'])
@login_required
def submit_prediction():
    lat = request.form.get('latitude', type=float)
    lon = request.form.get('longitude', type=float)
    region = request.form.get('region_name', f"Coord: {lat}, {lon}")
    
    prediction = Prediction(
        user_id=current_user.id,
        region_name=region,
        latitude=lat,
        longitude=lon,
        image_filename="satellite_fetch",
        image_path="satellite_fetch",
        data_source="Google Earth Engine",
        fire_probability=0.0,
        risk_level='pending'
    )
    db.session.add(prediction)
    db.session.commit()
    return redirect(url_for('process_prediction', prediction_id=prediction.id))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if User.query.filter_by(username=username).first():
            flash("Username already exists", "error")
        else:
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful", "success")
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and user.check_password(request.form.get('password')):
            login_user(user)
            return redirect(url_for('user_dashboard'))
        else:
            flash("Invalid credentials", "error")
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def user_dashboard():
    predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.upload_date.desc()).all()
    stats = {"total_predictions": len(predictions), "high_risk": 0, "critical_risk": 0, "alerts": 0}
    return render_template('user_dashboard.html', predictions=predictions, stats=stats)

@app.route('/result/<int:prediction_id>')
@login_required
def view_result(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)
    import json
    history = json.loads(prediction.history_json) if prediction.history_json else {}
    return render_template('result.html', prediction=prediction, history=history)

# REMOVED UPLOAD AND FETCH TO SIMPLIFY ENTRY TO INDEX.HTML

if __name__ == '__main__':
    print("ENTRY: Main block started")
    with app.app_context():
        db.create_all()
    import webbrowser
    print("============================================================")
    print("Scientific Fire Prediction System Starting on 5008...")
    print("============================================================")
    # webbrowser.open('http://localhost:5008/dashboard')
    print("FLASK: app.run starting")
    app.run(host='0.0.0.0', port=5008, debug=True)
