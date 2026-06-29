from sqlalchemy import Column, Float, ForeignKey, Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import relationship
from app.db.session import Base
from pydantic import BaseModel
from typing import Optional

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    # Add other fields that can be updated here

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    national_id = Column(String, unique=True, index=True, nullable=False)
    phone_number = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="member")
    # State tracking
    is_active = Column(Boolean, default=True)
    is_approved = Column(Boolean, default=False)
    deleted_at = Column(DateTime, nullable=True)
    transfers = relationship("TransferModel", back_populates="user")



class UserDeposit(Base):
    __tablename__ = "user_deposit"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, default="completed")  # 'pending', 'completed', or 'failed'
    created_at = Column(DateTime(timezone=True), server_default=func.now())