from fastapi import Request, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user_session import UserSession

def log_user_session(request: Request, db: Session = Depends(get_db)):
    # 1. Get User Agent (Device Info)
    user_agent = request.headers.get("user-agent")
    
    # 2. Get User ID (Assuming you have a current_user dependency)
    user_id = request.state.user.id 
    
    # 3. Create or Update session record
    session = UserSession(
        user_id=user_id,
        device_info=user_agent,
        ip_address=request.client.host
    )
    db.add(session)
    db.commit()