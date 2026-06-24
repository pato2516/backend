import uvicorn
from fastapi import FastAPI
from app.api.v1.endpoints import auth
from app.api.v1.endpoints import dashboard
from app.api.v1.endpoints import loans
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import transfers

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


# Include the auth router
app.include_router(auth.router, prefix="/api/v1/auth", tags=["User Management"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Admin Dashboard"])
app.include_router(loans.router, prefix="/api/v1/loans", tags=["Loans Management"])
app.include_router(transfers.router, prefix="/api/v1/transfers", tags=["Transfers Management"])




if __name__ == "__main__":
    # This command tells the server to actually start
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)