from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
import datetime
import enum
from app.db.session import Base

class TransferStatus(enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"

class TransferModel(Base):
    __tablename__ = "transfers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Cascade delete ensures transfers are removed if the user is deleted
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Use Numeric for currency (12 digits total, 2 after the decimal)
    amount = Column(Numeric(12, 2), nullable=False)
    
    status = Column(
        Enum(TransferStatus, name="transfer_status_enum"), 
        default=TransferStatus.PENDING, 
        nullable=False
    )
    
    # Removed () from datetime.datetime.now so it calls the function per insert
    created_at = Column(DateTime, default=datetime.datetime.now())

    # Relationship setup
    user = relationship(
        "User", 
        back_populates="transfers",
        primaryjoin="TransferModel.user_id == User.id"
    )



