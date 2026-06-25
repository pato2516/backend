from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.user import User
from app.schemas.roles import RoleUpdateSchema
from app.api.deps import get_current_user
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





@router.patch("/admin/users/{user_id}/role", status_code=status.HTTP_200_OK)
def update_user_clearance_role(
    user_id: int,
    payload: RoleUpdateSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Security Check: Enforce that only admins can call this endpoint
    if getattr(current_user, "role", None) != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access Denied: Administrative security clearance required."
        )
        
    # 2. Input Validation: Explicit check to prevent malicious string insertions
    target_role = payload.role.lower().strip()
    if target_role not in ["admin", "member"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Invalid role specification. Allowed values are 'admin' or 'member'."
        )
        
    # 3. Target Verification: Ensure the user being changed actually exists
    target_member = db.query(User).filter(User.id == user_id).first()
    if not target_member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"User identity profile with ID #{user_id} could not be located."
        )
        
    # 4. Prevent Self-Demotion: Lock admins from accidentally revoking their own access
    if target_member.id == current_user.id and target_role != "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Operation rejected: You cannot revoke administrative clearance from your own active session."
        )

    # 5. Commit state change to database
    try:
        target_member.role = target_role
        db.commit()
        db.refresh(target_member)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while modifying security credentials."
        )
        
    return {
        "status": "success",
        "message": f"Successfully updated system access level for user #{user_id} to {target_role}."
    }