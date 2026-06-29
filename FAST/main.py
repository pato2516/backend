from sqlalchemy import func
import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Request
from app.api.v1.endpoints import deposits
from app.api.deps import get_current_user
from app.models.user_session import UserSession
from app.db.session import SessionLocal, get_db
from app.api.v1.endpoints import savings
from app.api.v1.endpoints import auth
from app.api.v1.endpoints import dashboard
from app.api.v1.endpoints import loans
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import transfers
from app.services.scheduler import start_scheduler
from app.api.admin import settings 
from app.api.v1.endpoints import middleware
from sqlalchemy.orm import Session
import user_agents
from datetime import datetime, timezone
from fastapi import Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials




app = FastAPI()


# This is the crucial part that fixes your error
origins = [
    "http://localhost:5173",  # Matches the origin in your console error
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods (POST, GET, etc.)
    allow_headers=["*"],  # Allows all headers
)
@app.on_event("startup")
def startup_event():
    start_scheduler()

# Include the auth router
app.include_router(auth.router, prefix="/api/v1/auth", tags=["User Management"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Admin Dashboard"])
app.include_router(loans.router, prefix="/api/v1/loans", tags=["Loans Management"])
app.include_router(transfers.router, prefix="/api/v1/transfers", tags=["Transfers Management"])
app.include_router(savings.router, prefix="/api/v1/savings", tags=["Savings Management"])
app.include_router(settings.router, prefix="/api/v1/admin/settings", tags=["Admin Settings"])
app.include_router(deposits.router, prefix="/api/v1/deposits", tags=["Deposits Management"])




@app.post("/api/v1/sessions/ping")
async def session_heartbeat(
    request: Request, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # 1. Safely extract user context from the validated dependency
    # Use current_user.email if your UserSession table links via email instead of integer IDs
    user_id = current_user.id 
    
    # 2. Extract and parse raw User-Agent header strings natively
    raw_user_agent = request.headers.get("user-agent", "Unknown Device")
    ua_lower = raw_user_agent.lower()
    
    # Simple Natively Parsed Browser Detection Matrix
    if "edg/" in ua_lower:
        browser = "Edge"
    elif "chrome/" in ua_lower and "safari/" in ua_lower:
        browser = "Chrome"
    elif "firefox/" in ua_lower:
        browser = "Firefox"
    elif "safari/" in ua_lower and "chrome/" not in ua_lower:
        browser = "Safari"
    else:
        browser = "Unknown Browser"
        
    # Simple Natively Parsed OS Detection Matrix
    if "windows" in ua_lower:
        os_name = "Windows"
    elif "macintosh" in ua_lower or "mac os" in ua_lower:
        os_name = "macOS"
    elif "android" in ua_lower:
        os_name = "Android"
    elif "iphone" in ua_lower or "ipad" in ua_lower:
        os_name = "iOS"
    elif "linux" in ua_lower:
        os_name = "Linux"
    else:
        os_name = "Unknown OS"

    # Assemble the final device identifier token string
    device_string = f"{browser} on {os_name}"

    # 3. Query the live audit table to update or append the telemetry frame
    session = db.query(UserSession).filter(UserSession.user_id == user_id).first()

    if session:
        # User is already active; bump their timestamp forward and update device details
        session.last_active = func.now()
        session.device_info = device_string
        session.ip_address = request.client.host
    else:
        # First check-in event for this tracking window; build a new row entry
        new_session = UserSession(
            user_id=user_id,
            device_info=device_string,
            ip_address=request.client.host,
            login_time=func.now(),
            last_active=func.now()
        )
        db.add(new_session)

    # 4. Flush changes to PostgreSQL and close state execution cleanly
    db.commit()
    return {"status": "alive"}


# --- 2. The Admin Telemetry Ledger Endpoint ---
# This feeds the AdminActivityView data grid in your React dashboard
@app.get("/api/v1/admin/sessions")
def get_user_activity(db: Session = Depends(get_db)):
    # Optimized query: Only pull the columns your frontend actually renders
    # This prevents loading heavy unneeded object overhead from PostgreSQL
    active_sessions = db.query(
        UserSession.id,
        UserSession.user_id,
        UserSession.device_info,
        UserSession.login_time,
        UserSession.last_active
    ).order_by(UserSession.login_time.desc()).all()
    
    payload = []
    now_utc = datetime.now(timezone.utc)

    for s in active_sessions:
        # Fallback values to prevent NoneType calculation breaks
        login = s.login_time or now_utc
        active = s.last_active or now_utc
        
        # Calculate duration in minutes cleanly
        duration = max(0.0, (active - login).total_seconds() / 60)
        
        payload.append({
            "id": s.id,
            "user_id": f"User #{s.user_id}",      # Maps to {session.user_id} in React
            "device_info": s.device_info or "Unknown Client Terminal", # Maps to {session.device_info}
            "duration_minutes": duration,         # Maps to {session.duration_minutes}
            "national_id": f"UID-{s.user_id}"     # Standardized identifier tag fallback
        })
        
    return payload

if __name__ == "__main__":
    # This command tells the server to actually start
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)