from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    predictions = db.relationship('Prediction', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Prediction(db.Model):
    """Prediction model for storing fire prediction results"""
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Image information
    image_filename = db.Column(db.String(255), nullable=False)
    image_path = db.Column(db.String(500), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Location data
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    region_name = db.Column(db.String(200))
    
    # Prediction results
    fire_probability = db.Column(db.Float, nullable=True)
    risk_level = db.Column(db.String(20), nullable=True)  # low, moderate, high, critical
    
    # Environmental features
    avg_temperature = db.Column(db.Float)
    max_temperature = db.Column(db.Float)
    min_temperature = db.Column(db.Float)
    temperature_gradient = db.Column(db.Float)
    ndvi_value = db.Column(db.Float)
    vegetation_stress = db.Column(db.Float)
    
    # Model outputs
    heatmap_path = db.Column(db.String(500))
    segmentation_path = db.Column(db.String(500))
    confidence_score = db.Column(db.Float)
    
    # Status
    processing_status = db.Column(db.String(50), default='pending')  # pending, processing, completed, failed
    data_source = db.Column(db.String(100), default='Upload')  # Upload, Google Earth Engine
    alert_triggered = db.Column(db.Boolean, default=False)
    
    # Results and Data Storage
    history_json = db.Column(db.Text)  # Stores JSON of historical data for graphs
    notes = db.Column(db.Text)         # Stores scientific heuristic warnings
    processed_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Prediction {self.id} - Risk: {self.risk_level}>'


class SatelliteData(db.Model):
    """Model for storing satellite data metadata"""
    __tablename__ = 'satellite_data'
    
    id = db.Column(db.Integer, primary_key=True)
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id'))
    
    satellite_source = db.Column(db.String(50))  # MODIS, Sentinel, Landsat
    acquisition_date = db.Column(db.DateTime)
    band_type = db.Column(db.String(50))  # Thermal, NDVI, etc.
    
    # Data quality
    cloud_coverage = db.Column(db.Float)
    data_quality_score = db.Column(db.Float)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SatelliteData {self.satellite_source} - {self.acquisition_date}>'


class Alert(db.Model):
    """Model for storing fire alerts"""
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id'))
    
    alert_type = db.Column(db.String(50))  # warning, critical
    alert_message = db.Column(db.Text)
    
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    region_name = db.Column(db.String(200))
    
    fire_probability = db.Column(db.Float)
    risk_level = db.Column(db.String(20))
    
    is_acknowledged = db.Column(db.Boolean, default=False)
    acknowledged_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    acknowledged_at = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Alert {self.id} - {self.alert_type}>'


class SystemLog(db.Model):
    """Model for system activity logs"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    action = db.Column(db.String(100))
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SystemLog {self.action} at {self.created_at}>'
