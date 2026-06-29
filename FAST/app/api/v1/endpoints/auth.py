from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func
from app.models.user_session import UserSession
from app.core.security import verify_password
from fastapi import APIRouter, Depends, HTTPException, status, Request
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
def login(
    request: Request, 
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    # --- Debug Information Hooks ---
    print(f"DEBUG: Incoming username/ID: '{form_data.username}'")
    all_users = db.query(User).all()
    print(f"DEBUG: All emails in database: {[u.email for u in all_users]}")
        
    # 1. Query the user matrix
    user = db.query(User).filter(
        (User.email == form_data.username) | 
        (User.national_id == form_data.username)
    ).first()
    
    print(f"DEBUG: Found user in DB: {user}")

    # 2. Check if user exists
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email/ID or password")

    # 3. Check password integrity
    is_password_correct = verify_password(form_data.password, user.hashed_password)
    print(f"DEBUG: Password verification result: {is_password_correct}")
    
    if not is_password_correct:
        raise HTTPException(status_code=401, detail="Incorrect email/ID or password")

    # 4. Check approval state
    if not user.is_approved:
        raise HTTPException(status_code=403, detail="Account pending admin approval")

    # === AUTOMATIC USER SESSION TELEMETRY REGISTRATION ===
    try:
        print(f"DEBUG: Initializing session tracking for user ID: {user.id}")
        
        # Extract and string-parse incoming client terminal properties
        raw_user_agent = request.headers.get("user-agent", "Unknown Device")
        ua_lower = raw_user_agent.lower()
        
        # Native Engine Browser Matrix
        if "edg/" in ua_lower: browser = "Edge"
        elif "chrome/" in ua_lower and "safari/" in ua_lower: browser = "Chrome"
        elif "firefox/" in ua_lower: browser = "Firefox"
        elif "safari/" in ua_lower and "chrome/" not in ua_lower: browser = "Safari"
        else: browser = "Unknown Browser"
            
        # Native Engine OS Matrix
        if "windows" in ua_lower: os_name = "Windows"
        elif "macintosh" in ua_lower or "mac os" in ua_lower: os_name = "macOS"
        elif "android" in ua_lower: os_name = "Android"
        elif "iphone" in ua_lower or "ipad" in ua_lower: os_name = "iOS"
        elif "linux" in ua_lower: os_name = "Linux"
        else: os_name = "Unknown OS"
        
        device_string = f"{browser} on {os_name}"
        client_ip = request.client.host if request.client else "127.0.0.1"
        print(f"DEBUG: Parsed connection details -> Device: {device_string} | IP: {client_ip}")

        # Query existing tracking context row to prevent unique constraints violations
        existing_session = db.query(UserSession).filter(UserSession.user_id == user.id).first()
        
        if existing_session:
            print(f"DEBUG: Modifying existing session record for user {user.id}")
            existing_session.login_time = func.now()
            existing_session.last_active = func.now()
            existing_session.device_info = device_string
            existing_session.ip_address = client_ip
        else:
            print(f"DEBUG: Constructing new active session row context for user {user.id}")
            new_session = UserSession(
                user_id=user.id,
                device_info=device_string,
                ip_address=client_ip,
                login_time=func.now(),
                last_active=func.now()
            )
            db.add(new_session)
            
        db.commit() # Push session row transaction state to PostgreSQL
        print("DEBUG: User session successfully committed to table registries.")

    except Exception as session_err:
        db.rollback() # Safely roll back transaction context to prevent thread corruption
        print(f"CRITICAL: Telemetry registration encountered an exception: {str(session_err)}")
        traceback.print_exc()
    # =====================================================

    # 5. Success Flow Execution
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