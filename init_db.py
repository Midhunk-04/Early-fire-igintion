from app import app, db
from models import User
from werkzeug.security import generate_password_hash

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        user = User(username='admin', email='admin@example.com')
        user.set_password('admin123')
        db.session.add(user)
        db.session.commit()
        print("User 'admin' created!")
    else:
        print("User 'admin' already exists.")
