from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User, UserDeposit
from app.schemas.user import MobileMoneyPaymentRequest
from app.api.deps import get_current_user  # Your existing dependency resolving authorized users

router = APIRouter()

@router.post("/payments", status_code=status.HTTP_201_CREATED)
async def create_mobile_money_deposit(
    payload: MobileMoneyPaymentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # Changed type hint to User object
):
    try:
        # 1. Create a new database entity record with user profiles injected securely
        # FIX: Using dot notation (current_user.id) instead of .get()
        new_deposit = UserDeposit(
            user_id=current_user.id,
            full_name=getattr(current_user, "full_name", "Anonymous Member"), # Safe fallback if full_name attribute doesn't exist
            phone_number=getattr(current_user, "phone_number", payload.phone_number), # Fallback to payload phone if user has none
            amount=payload.amount,
            status="completed" # Simulating instantaneous success pipeline criteria
        )
        
        # 2. Stage transaction registry entry
        db.add(new_deposit)
        db.commit()
        db.refresh(new_deposit)
        
        return {
            "status": "success",
            "detail": "STK Push prompt sent successfully! Please check your handset to authorize the transaction.",
            "deposit_id": new_deposit.id
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transactional logging vault failure: {str(e)}"
        )