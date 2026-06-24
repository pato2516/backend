from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.models.user import User
from app.models.transfers import TransferModel, TransferStatus
from app.schemas.transfer import TransferCreate, TransferStatusUpdate

def get_all_transfers_service(db: Session) -> List[TransferModel]:
    """Retrieves the full list of transfers."""
    return db.query(TransferModel).all()

def approve_transfer(db: Session, transfer_id: int, update_data: TransferStatusUpdate):
    transfer = db.query(TransferModel).filter(TransferModel.id == transfer_id).first()
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    
    if transfer.status == TransferStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Cannot modify a completed transfer")
    
    transfer.status = update_data.status
    db.commit()
    db.refresh(transfer)
    return transfer




def create_new_transfer(db: Session, transfer_in: TransferCreate, user_id: str) -> TransferModel:
    """
    Creates a new transfer record in the database.
    """
    new_transfer = TransferModel(
        user_id=user_id,
        amount=transfer_in.amount,
        status=TransferStatus.PENDING # Ensure this matches your Enum
    )
    db.add(new_transfer)
    db.commit()
    db.refresh(new_transfer)
    return new_transfer



def get_filtered_transfers(db, status=None, search=None):
    query = db.query(TransferModel)
    
    if status:
        query = query.filter(TransferModel.status == status)
    
    if search:
        # Assuming you want to search by user name
        query = query.join(TransferModel.user).filter(User.full_name.ilike(f"%{search}%"))
        
    return query.all()



def get_filtered_transfers_service(db: Session, status: str = None, search: str = None):
    # Start with the base query
    query = db.query(TransferModel)
    
    # 1. Apply Status Filter
    if status:
        query = query.filter(TransferModel.status == status)
        
    # 2. Apply Search Filter (Join with User table)
    if search:
        # We join to access the User's name
        # .ilike makes it case-insensitive
        query = query.join(TransferModel.user).filter(
            User.full_name.ilike(f"%{search}%")
        )
        
    # 3. Execute the query
    return query.all()