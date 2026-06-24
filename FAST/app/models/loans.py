from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from datetime import datetime
from app.db.session import Base

class Loan(Base):
    __tablename__ = "loans"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id")) # Refers to users table
    amount = Column(Float)
    status = Column(String) 
    loan_type = Column(String) 
    created_at = Column(DateTime, default=datetime.datetime.now())