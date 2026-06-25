from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from app.db.session import Base
import enum
from app.schemas.loans import LoanStatus


class Loan(Base):
    __tablename__ = "loans"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id")) # Refers to users table
    amount = Column(Float)
    status = Column(String, default=LoanStatus.CLARIFICATION.value) 
    loan_type = Column(String, default="Pending") 
    created_at = Column(DateTime, default=datetime.now())