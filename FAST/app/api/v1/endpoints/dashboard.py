from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models import User as UserModel
from app.models.loans import Loan
from app.models.finance import Saving, ShareCapital

router = APIRouter()

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    # 1. User/Member Metrics
    total_members = db.query(UserModel).filter(UserModel.role == "member").count()
    active_members = db.query(UserModel).filter(UserModel.role == "member", UserModel.is_active == True).count()
    
    # 2. Loan Metrics
    total_loans = db.query(Loan).count()
    overdue_loans = db.query(Loan).filter(Loan.status == "overdue").count()
    
    # 3. Savings Metrics (Summing total balance)
    total_savings = db.query(func.sum(Saving.balance)).scalar() or 0
    savings_accounts = db.query(Saving).count()
    
    # 4. Share Capital Metrics
    total_share_capital = db.query(func.sum(ShareCapital.amount)).scalar() or 0
    total_shareholders = db.query(ShareCapital.user_id).distinct().count()

    return {
        "members": {
            "total": total_members, 
            "active": active_members
        },
        "loans": {
            "total_issued": total_loans, 
            "overdue": overdue_loans
        },
        "savings": {
            "total_amount": float(total_savings), 
            "accounts_count": savings_accounts
        },
        "share_capital": {
            "total_amount": float(total_share_capital), 
            "shareholders_count": total_shareholders
        }
    }