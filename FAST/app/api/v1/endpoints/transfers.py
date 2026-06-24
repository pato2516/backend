from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.models.transfers import TransferModel, TransferStatus
from app.models.user import User
from app.schemas.transfer import TransferRead, TransferStatusUpdate
from app.api.deps import get_current_user # Assume this validates the Supabase 
from app.services.transfer_service import create_new_transfer, get_filtered_transfers_service
from app.services.transfer_service import approve_transfer, get_all_transfers_service



router = APIRouter()

# 1. GET ALL TRANSFERS (Admin Only)


@router.get("/", response_model=List[TransferRead])
def get_all_transfers(
    status: Optional[TransferStatus] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    
    # Call the new service function
    return get_filtered_transfers_service(db, status=status, search=search)


from app.models.transfers import TransferModel, TransferStatus
from app.schemas.transfer import TransferCreate
@router.post("/create-transfer", response_model=TransferRead, status_code=status.HTTP_201_CREATED)
def create_transfer(
    transfer_in: TransferCreate,
    # Use Annotated to clarify that this is a dependency
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return create_new_transfer(db, transfer_in, current_user.id)


@router.patch("/{transfer_id}/status", response_model=TransferRead)
def update_transfer_status_endpoint(
    transfer_id: int,
    update_data: TransferStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check the role extracted from the token
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can update status")
    
    return approve_transfer(db, transfer_id, update_data)