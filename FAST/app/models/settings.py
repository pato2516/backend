from sqlalchemy import Column, String, Float
from app.db.session import Base

class SystemConfig(Base):
    __tablename__ = "system_configurations"
    
    key = Column(String, primary_key=True, index=True) # e.g., "LOAN_INTEREST_RATE"
    value = Column(Float)                              # e.g., 0.15
    description = Column(String)                       # e.g., "Annual interest rate for loans"