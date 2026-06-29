from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, String
from datetime import datetime
from app.db.session import Base

class Saving(Base):
    __tablename__ = "savings"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    balance = Column(Float, default=0.0)

class ShareCapital(Base):
    __tablename__ = "share_capital"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float)



class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    account_type = Column(String)  # "Voluntary Savings", "Mandatory Shares", "Fixed Deposit"
    action = Column(String)        # "Deposit", "Withdraw"
    amount = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)

class SavingsGroup(Base):
    __tablename__ = "savings_groups"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    members_count = Column(Integer, default=1)
    target_amount = Column(Float)
    current_amount = Column(Float, default=0.0)
    deadline = Column(String)
