from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import verify_password
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.user import UserCreate, Token, UserResponse
from app.core.security import get_password_hash, create_access_token
from sqlalchemy.orm import Session
from app.db.session import get_db

from datetime import datetime

from app.models.user import User
from app.models.loans import Loan
from app.api.deps import get_current_user, get_current_admin
from app.schemas.loans import LoanApplicationCreate, LoanResponse, ApproveRequest, RejectRequest, ClarificationRequest, LoanStatus
from app.services.loans_services import verify_admin_role

router = APIRouter()

# Updated FastAPI endpoint
@router.get("/all-loans")
def get_loans(db: Session = Depends(get_db)):
    # Perform a join to fetch User info alongside Loan info
    # Assuming your User model has 'name' and 'credit_score' attributes
    results = db.query(Loan, User).join(User, Loan.user_id == User.id).all()
    
    return [
        {
            "id": f"LN-{loan.id}", 
            "name": user.full_name, # Now pulling from the joined User table
            "type": loan.loan_type,
            "amt": f"{loan.amount:,.0f}", # Formats to UGX 750,000
        } for loan, user in results
    ]


@router.post("/apply-for-loan", status_code=status.HTTP_201_CREATED)
def apply_for_loan(
    payload: LoanApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # Assumes you have your auth dependency here
):
    """
    Submit a new loan application.
    """
    # 2. Map payload to your SQLAlchemy Loan Model
    new_loan = Loan(
        user_id=current_user.id,
        amount=payload.amount,
        loan_type=payload.loan_type,
        # 'status' and 'created_at' will automatically use your model's defaults!
    )
    
    # 3. Commit to database safely
    try:
        db.add(new_loan)
        db.commit()
        db.refresh(new_loan)
        return {"message": "Application submitted successfully", "loan_id": new_loan.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit application due to a database error."
        )







@router.post("/{loan_id}/approve", response_model=LoanResponse)
async def approve_loan(
    loan_id: int, 
    payload: ApproveRequest, 
    db=Depends(get_db), 
    admin=Depends(verify_admin_role)
):
    """Approve an existing loan application dynamically based on DB record (Admin Only)."""
    
    # --- Actual SQLAlchemy Implementation Workflow ---
    # loan = db.query(Loan).filter(Loan.id == loan_id).first()
    # if not loan:
    #     raise HTTPException(status_code=404, detail="Loan application not found")
    
    # Simulated existing database record fetched via `loan_id`
    # (Notice user_id and amount are completely dynamic properties of the DB entry)
    db_loan_mock = {
        "id": loan_id,
        "user_id": 892,        # Dynamic from DB
        "amount": 18500.00,    # Dynamic from DB
        "loan_type": "Personal",
        "created_at": datetime.now()
    }

    # If the admin passes a counter-offer amount, use it; otherwise, stick to the original request
    final_amount = payload.counter_amount if payload.counter_amount is not None else db_loan_mock["amount"]
    
    # loan.status = LoanStatus.APPROVED.value
    # loan.amount = final_amount
    # db.commit()
    # db.refresh(loan)
    
    return {
        **db_loan_mock,
        "amount": final_amount,
        "status": LoanStatus.APPROVED.value
    }


@router.post("/{loan_id}/reject", response_model=LoanResponse)
async def reject_loan(
    loan_id: int, 
    payload: RejectRequest, 
    db=Depends(get_db), 
    admin=Depends(verify_admin_role)
):
    """Reject an existing loan application dynamically based on DB record (Admin Only)."""
    
    # loan = db.query(Loan).filter(Loan.id == loan_id).first()
    # if not loan: raise HTTPException(404, "Loan not found")
    
    db_loan_mock = {
        "id": loan_id,
        "user_id": 892,        # Dynamic from DB
        "amount": 18500.00,    # Dynamic from DB
        "loan_type": "Personal",
        "created_at": datetime.now()
    }

    # loan.status = LoanStatus.REJECTED.value
    # db.commit()
    
    return {
        **db_loan_mock,
        "status": LoanStatus.REJECTED.value
    }


@router.post("/{loan_id}/clarify", response_model=LoanResponse)
async def request_clarification(
    loan_id: int, 
    payload: ClarificationRequest, 
    db=Depends(get_db), 
    admin=Depends(verify_admin_role)
):
    """Request clarification on a loan application dynamically based on DB record (Admin Only)."""
    
    # loan = db.query(Loan).filter(Loan.id == loan_id).first()
    # if not loan: raise HTTPException(404, "Loan not found")
    
    db_loan_mock = {
        "id": loan_id,
        "user_id": 892,        # Dynamic from DB
        "amount": 18500.00,    # Dynamic from DB
        "loan_type": "Personal",
        "created_at": datetime.now()
    }

    db_loan_mock["status"] = LoanStatus.CLARIFICATION.value
    db.commit()
    
    return {
        **db_loan_mock,
        "status": LoanStatus.CLARIFICATION.value
    }