from pydantic import BaseModel, EmailStr
from typing import Optional

# Used when a user registers
class UserCreate(BaseModel):
    full_name: str
    national_id: str  # 8-digit ID
    phone_number: str
    email: EmailStr
    password: str

# Used to return user info (without the password!)
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    is_active: bool

    class Config:
        from_attributes = True # Allows compatibility with SQLAlchemy models

# Used for JWT tokens
class Token(BaseModel):
    access_token: str
    token_type: str





