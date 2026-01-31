from app import app, db
import os

def reset_database():
    print("Reseting database...")
    with app.app_context():
        # Drop all tables
        db.drop_all()
        print("Dropped all tables.")
        
        # Create all tables with new schema
        db.create_all()
        print("Created new tables.")
        
        # We can also execute init_db logic here if needed
        from models import User
        if not User.query.filter_by(username='admin').first():
            user = User(username='admin', email='admin@firepredict.com', is_admin=True)
            user.set_password('admin123')
            db.session.add(user)
            db.session.commit()
            print("Admin user created.")

if __name__ == "__main__":
    reset_database()
