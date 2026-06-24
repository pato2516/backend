from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import verify_password
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.user import UserCreate, Token, UserResponse
from app.core.security import get_password_hash, create_access_token
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User, UserUpdate
from datetime import datetime

from app.models import User as UserModel
from app.api.deps import get_current_user, get_current_admin

router = APIRouter()

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Add these debug lines
    print(f"DEBUG: Incoming username/ID: '{form_data.username}'")
    # Temporary debug inside login route
    all_users = db.query(User).all()
    print(f"DEBUG: All emails in database: {[u.email for u in all_users]}")
        
    # 1. Query the user
    user = db.query(User).filter(
        (User.email == form_data.username) | 
        (User.national_id == form_data.username)
    ).first()
    
    print(f"DEBUG: Found user in DB: {user}")

    # 2. Check if user exists
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email/ID or password")

    # 3. Check password
    is_password_correct = verify_password(form_data.password, user.hashed_password)
    print(f"DEBUG: Password verification result: {is_password_correct}")
    
    if not is_password_correct:
        raise HTTPException(status_code=401, detail="Incorrect email/ID or password")

    # 4. Check approval
    if not user.is_approved:
        raise HTTPException(status_code=403, detail="Account pending admin approval")

    # 5. Success
    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer"}



 


#User Registration
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: Session = Depends(get_db)):
    # 1. Check for existing user
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account with this email already exists"
        )
    
    # 2. Safely create user with default role
    try:
        new_user = User(
            full_name=user_in.full_name,
            national_id=user_in.national_id,
            phone_number=user_in.phone_number,
            email=user_in.email,
            hashed_password=get_password_hash(user_in.password),
            is_active=True,
            is_approved=False,  # Admin must approve
            role="member"       # Explicitly set to prevent null issues
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except Exception as e:
        db.rollback()
        print(f"DEBUG: Database error during registration: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create account. Please try again."
        )


#Approve User Registration Here!
@router.patch("/approve-user/{user_id}")
def approve_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update the field
    user.is_approved = True
    
    # Explicitly add to session and commit
    db.add(user)
    db.commit()
    
    # Refresh ensures you see the data as it exists in the DB
    db.refresh(user)
    
    return {"message": "User approved successfully"}





#Delete user Here!

@router.delete("/admin/users/{user_id}", status_code=status.HTTP_200_OK)
async def admin_delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin) # Only admins can reach this
):
    # 1. Fetch the user
    target_user = db.query(User).filter(User.id == user_id).first()
    
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User record not found"
        )
        
    # 2. Safety check: prevent self-deletion
    if target_user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Administrators cannot delete their own accounts"
        )

    # 3. Perform Soft Delete (Preserves audit trail)
    try:
        target_user.is_active = False
        target_user.deleted_at = datetime.now()
        db.commit()
        
        # 4. Optional: Log this action in an AuditLog table
        # log_action(db, admin_id=current_admin.id, action="DELETE_USER", target_id=user_id)
        
        return {"message": f"User {user_id} has been deactivated and removed from active access"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database transaction failed during deletion"
        )




@router.get("/users", response_model=list[UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    return db.query(UserModel).all()





# @router.get("/users/{user_id}")
# def get_user(user_id: int):
#     # Logic to fetch user from your database
#     user = db.query(User).filter(User.id == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     return user

# @router.put("/users/{user_id}")
# def update_user(user_id: int, update_data: UserUpdate):
#     # Logic to update user in your database
#     user = db.query(User).filter(User.id == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
    
#     # Update fields
#     for key, value in update_data.dict(exclude_unset=True).items():
#         setattr(user, key, value)
#     db.commit()
#     return {"message": "User updated successfully"}