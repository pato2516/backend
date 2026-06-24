# reset_admin.py
from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash # Use the exact same hash function

db = SessionLocal()
admin = db.query(User).filter(User.email == "admin@sacco.com").first()

if admin:
    admin.hashed_password = get_password_hash("admin123") # Set your desired password
    db.commit()
    print("Admin password updated successfully.")
else:
    print("Admin user not found.")
db.close()