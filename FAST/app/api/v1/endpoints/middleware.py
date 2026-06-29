from fastapi import APIRouter, Depends, FastAPI, Request
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.db.session import SessionLocal, get_db # Adjust to your setup
from app.models.user_session import UserSession

app = FastAPI()

@app.middleware("http")
async def track_user_activity(request: Request, call_next):
    response = await call_next(request)
    
    # Only track if the user is authenticated (e.g., if you have a user ID in state)
    if hasattr(request.state, "user_id"):
        db = SessionLocal()
        # Find the active session or create a new one
        session = db.query(UserSession).filter_by(user_id=request.state.user_id).first()
        
        if session:
            session.last_active = func.now()
        else:
            # Create a new session entry
            new_session = UserSession(
                user_id=request.state.user_id,
                device_info=request.headers.get("user-agent"),
                ip_address=request.client.host
            )
            db.add(new_session)
        
        db.commit()
        db.close()
        
    return response



@app.get("/sessions")
def get_user_activity(db: Session = Depends(get_db)):
    sessions = db.query(UserSession).all()
    return [
        {
            "user": s.user_id,
            "device": s.device_info,
            "duration_minutes": (s.last_active - s.login_time).total_seconds() / 60
        } for s in sessions
    ]