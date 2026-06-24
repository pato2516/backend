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


@router.put("/apply-for-loan")
def apply_for_loan():
    pass