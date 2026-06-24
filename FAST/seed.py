# seed.py
from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash  # Assuming you have this function

def seed_admin():
    db = SessionLocal()
    admin_email = "admin@sacco.com"
    
    # Check if admin already exists
    admin = db.query(User).filter(User.email == admin_email).first()
    
    if not admin:
        # Create a new admin if they don't exist
        admin = User(
            full_name="SysAdmin",
            email="admin@sacco.com",
            national_id="ADMIN-001",           # Required if your model has this field
            phone_number="0700000000",          # Required if your model has this field
            hashed_password=get_password_hash("admin123"),
            role="admin",
            is_approved=True,                  # Critical for bypass
            is_active=True
        )
        db.add(admin)
        print("Admin user created successfully.")
    else:
        # Update existing admin
        admin.is_approved = True
        admin.role = "admin"
        print("Admin user already existed, updated status to approved.")
    
    db.commit()
    db.close()

if __name__ == "__main__":
    seed_admin()