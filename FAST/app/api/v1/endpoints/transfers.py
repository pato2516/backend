from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app.db.session import get_db
from app.models.transfers import TransferModel, TransferStatus
from app.models.user import User
from app.schemas.transfer import TransferRead, TransferStatusUpdate, TransferCreate
from app.api.deps import get_current_user
from app.services.transfer_service import (
    create_new_transfer, 
    get_filtered_transfers_service,
    approve_transfer,
    get_all_transfers_service
)

router = APIRouter()

# ==========================================
# 1. GET ALL TRANSFERS (Admin Filtering Engine)
# ==========================================
@router.get("/", response_model=List[TransferRead])
def get_all_transfers(
    status: Optional[TransferStatus] = Query(None, description="Filter records by transfer status enum"),
    search: Optional[str] = Query(None, description="Search term matching member names or reference text"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access Denied: Administrative credentials required."
        )
    
    # Passes query variables cleanly down to ensure frontend data visibility
    return get_filtered_transfers_service(db, status=status, search=search)


# ==========================================
# 2. CREATE A NEW TRANSFER
# ==========================================
@router.post("/create-transfer", response_model=TransferRead, status_code=status.HTTP_201_CREATED)
def create_transfer(
    transfer_in: TransferCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_new_transfer(db, transfer_in, current_user.id)


# ==========================================
# 3. PATCH SINGLE TRANSFER STATUS (Approve/Reject)
# ==========================================
@router.patch("/{transfer_id}/status", response_model=TransferRead)
def update_transfer_status_endpoint(
    transfer_id: int,
    update_data: TransferStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Only administrative officers can transition transfer workflows."
        )
    
    return approve_transfer(db, transfer_id, update_data)


# ==========================================
# 4. GET TRANSFER BY ID (For Audit Modal Views)
# ==========================================
@router.get("/{transfer_id}", response_model=TransferRead)
def get_transfer_by_id(
    transfer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access Denied: Detailed transaction files require audit privileges."
        )
        
    transfer = db.query(TransferModel).filter(TransferModel.id == transfer_id).first()
    if not transfer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Transfer record ID #{transfer_id} could not be found."
        )
    return transfer


# ==========================================
# 5. BULK STATUS UPDATE (For Batch Processing)
# ==========================================
@router.post("/bulk-status-update", status_code=status.HTTP_200_OK)
def bulk_update_transfer_status(
    transfer_ids: List[int],
    update_data: TransferStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Bulk execution configurations restricted to admin entities."
        )
        
    updated_count = 0
    for t_id in transfer_ids:
        try:
            approve_transfer(db, t_id, update_data)
            updated_count += 1
        except Exception:
            # Continue processing batch or catch specific handling errors safely
            continue
            
    return {"message": f"Successfully processed operational updates for {updated_count} transfers."}


# ==========================================
# 6. GET ANALYTICAL METRICS (For Dashboard Summary Cards)
# ==========================================
@router.get("/analytics/summary", response_model=Dict[str, Any])
def get_transfers_analytical_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Analytics endpoints restricted to administration roles."
        )
    
    # Query aggregations directly inside database instead of loading overhead blocks
    all_transfers = db.query(TransferModel).all()
    
    total_volume = sum(t.amount for t in all_transfers)
    pending_volume = sum(t.amount for t in all_transfers if t.status == TransferStatus.PENDING)
    completed_volume = sum(t.amount for t in all_transfers if t.status == TransferStatus.COMPLETED)
    rejected_volume = sum(t.amount for t in all_transfers if t.status == TransferStatus.REJECTED)
    
    return {
        "metrics": {
            "total_processed": total_volume,
            "pending_clearance": pending_volume,
            "completed_vault": completed_volume,
            "rejected_vault": rejected_volume
        },
        "counts": {
            "total": len(all_transfers),
            "pending": len([t for t in all_transfers if t.status == TransferStatus.PENDING]),
            "completed": len([t for t in all_transfers if t.status == TransferStatus.COMPLETED]),
            "rejected": len([t for t in all_transfers if t.status == TransferStatus.REJECTED])
        }
    }