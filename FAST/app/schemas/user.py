from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from pydantic import BaseModel, Field, field_validator
import re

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




class MobileMoneyPaymentRequest(BaseModel):
    amount: float = Field(..., gt=500, description="Deposit amount must be greater than 500 UGX")
    phone_number: str = Field(..., description="Phone number with country extension format")

    @field_validator("phone_number")
    @classmethod
    def validate_uganda_msisdn(cls, value: str) -> str:
        # Validates that it matches the '+2567...' standard sent by the frontend
        clean_val = value.replace(" ", "")
        if not re.match(r"^\+256\d{9}$", clean_val):
            raise ValueError("Phone number must match format: +256XXXXXXXXX (9 digits after code)")
        return clean_val



