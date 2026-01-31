import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'fire-prediction-secret-key-2026'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///fire_prediction.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload settings
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'tif', 'tiff', 'hdf', 'nc', 'jpg', 'jpeg', 'png'}
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # Admin credentials
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'admin123'
    
    # Model settings
    MODEL_PATH = 'models'
    HEATMAP_PATH = 'static/heatmaps'
    SEGMENTATION_PATH = 'static/segmentations'
    GRAPH_PATH = 'static/graphs'
    
    # Fire risk thresholds
    RISK_THRESHOLDS = {
        'low': 0.25,
        'moderate': 0.50,
        'high': 0.75,
        'critical': 0.90
    }
    
    # Satellite data settings
    SATELLITE_SOURCES = ['MODIS', 'Sentinel-2', 'Sentinel-3', 'Landsat-8', 'Landsat-9']
    TEMPORAL_WINDOW = 30  # days
    
class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
