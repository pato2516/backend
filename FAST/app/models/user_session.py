from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.session import Base
from sqlalchemy.orm import relationship

class UserSession(Base):
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    # Linking to your User table
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    device_info = Column(String)
    login_time = Column(DateTime, default=func.now())
    last_active = Column(DateTime, default=func.now(), onupdate=func.now())
    ip_address = Column(String)
    # Optional: link back to User model for easy joining
    user = relationship("User")