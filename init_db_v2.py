from flask_sqlalchemy import SQLAlchemy
from flask import Flask
import os

# Manual setup to avoid app.py imports
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instance/fire_prediction.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

from models import User

with app.app_context():
    # Ensure instance folder exists
    os.makedirs('instance', exist_ok=True)
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        user = User(username='admin', email='admin@example.com')
        user.set_password('admin123')
        db.session.add(user)
        db.session.commit()
        print("User 'admin' created!")
    else:
        print("User 'admin' already exists.")
